#!/usr/bin/env python3
"""Dependency-free static validator for Agent Team Specification v1."""
from __future__ import annotations

import argparse
import fnmatch
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ALLOWED_TOPOLOGIES = {
    "single-agent",
    "plan-execute-review",
    "explore-plan-execute",
    "parallel-specialists",
    "generate-review-revise",
    "high-risk-gated",
    "batch-workers",
}
ALLOWED_SANDBOX = {"read-only", "workspace-write"}
ALLOWED_GATE_TYPES = {"command", "schema-validation", "independent-review", "human-approval"}
REQUIRED_PROFILE = {"decomposability", "coupling", "uncertainty", "risk", "verifiability", "repetition"}


@dataclass
class Finding:
    level: str
    code: str
    message: str
    path: str = "$"

    def as_dict(self) -> dict[str, str]:
        return {"level": self.level, "code": self.code, "message": self.message, "path": self.path}


def load(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"file not found: {path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}")
    if not isinstance(value, dict):
        raise ValueError("top-level value must be an object")
    return value


def has_path_overlap(a: list[str], b: list[str]) -> bool:
    for left in a:
        for right in b:
            if left == "*" or right == "*" or left == right:
                return True
            left_prefix = left.rstrip("/***").rstrip("/*")
            right_prefix = right.rstrip("/***").rstrip("/*")
            if left_prefix and right_prefix and (left_prefix.startswith(right_prefix + "/") or right_prefix.startswith(left_prefix + "/")):
                return True
            if fnmatch.fnmatch(left, right) or fnmatch.fnmatch(right, left):
                return True
    return False


def transitive_dependencies(tasks: dict[str, dict[str, Any]]) -> dict[str, set[str]]:
    memo: dict[str, set[str]] = {}
    visiting: set[str] = set()

    def visit(task_id: str) -> set[str]:
        if task_id in memo:
            return memo[task_id]
        if task_id in visiting:
            raise RuntimeError(task_id)
        visiting.add(task_id)
        deps: set[str] = set()
        for dep in tasks[task_id].get("depends_on", []):
            if dep in tasks:
                deps.add(dep)
                deps.update(visit(dep))
        visiting.remove(task_id)
        memo[task_id] = deps
        return deps

    for task_id in tasks:
        visit(task_id)
    return memo


def validate(data: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []

    def error(code: str, message: str, path: str = "$") -> None:
        findings.append(Finding("error", code, message, path))

    def warn(code: str, message: str, path: str = "$") -> None:
        findings.append(Finding("warning", code, message, path))

    required_top = ["spec_version", "task", "workload_profile", "topology", "agents", "tasks", "gates", "failure_policy", "budget", "deliverables"]
    for key in required_top:
        if key not in data:
            error("missing-field", f"missing required field: {key}", f"$.{key}")

    if data.get("spec_version") != "1.0":
        error("unsupported-version", "spec_version must be '1.0'", "$.spec_version")

    task_meta = data.get("task")
    if not isinstance(task_meta, dict):
        error("invalid-task", "task must be an object", "$.task")
    else:
        for key in ("id", "objective", "acceptance_criteria"):
            if not task_meta.get(key):
                error("invalid-task", f"task.{key} is required", f"$.task.{key}")

    profile = data.get("workload_profile")
    if not isinstance(profile, dict):
        error("invalid-profile", "workload_profile must be an object", "$.workload_profile")
        profile = {}
    else:
        missing = REQUIRED_PROFILE - set(profile)
        for key in sorted(missing):
            error("missing-profile-score", f"missing score: {key}", f"$.workload_profile.{key}")
        for key in REQUIRED_PROFILE & set(profile):
            value = profile[key]
            if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 4:
                error("invalid-profile-score", f"{key} must be an integer 0..4", f"$.workload_profile.{key}")

    topology = data.get("topology")
    if not isinstance(topology, dict):
        error("invalid-topology", "topology must be an object", "$.topology")
        topology = {}
    else:
        name = topology.get("name")
        if name not in ALLOWED_TOPOLOGIES:
            error("invalid-topology-name", f"unsupported topology: {name}", "$.topology.name")
        max_threads = topology.get("max_threads")
        if not isinstance(max_threads, int) or isinstance(max_threads, bool) or not 1 <= max_threads <= 16:
            error("invalid-max-threads", "max_threads must be an integer 1..16", "$.topology.max_threads")
        max_depth = topology.get("max_depth")
        if not isinstance(max_depth, int) or isinstance(max_depth, bool) or not 1 <= max_depth <= 4:
            error("invalid-max-depth", "max_depth must be an integer 1..4", "$.topology.max_depth")
        elif max_depth > 1:
            warn("recursive-delegation", "max_depth > 1 increases fan-out and predictability risk", "$.topology.max_depth")
        if topology.get("write_isolation") not in {"single-writer", "path-ownership", "worktree-per-worker"}:
            error("invalid-write-isolation", "unsupported write_isolation", "$.topology.write_isolation")

    agents_raw = data.get("agents")
    agents: dict[str, dict[str, Any]] = {}
    if not isinstance(agents_raw, list) or not agents_raw:
        error("invalid-agents", "agents must be a non-empty array", "$.agents")
    else:
        for i, agent in enumerate(agents_raw):
            path = f"$.agents[{i}]"
            if not isinstance(agent, dict):
                error("invalid-agent", "agent must be an object", path)
                continue
            agent_id = agent.get("id")
            if not isinstance(agent_id, str) or not agent_id:
                error("invalid-agent-id", "agent.id is required", path + ".id")
                continue
            if agent_id in agents:
                error("duplicate-agent", f"duplicate agent id: {agent_id}", path + ".id")
            agents[agent_id] = agent
            if agent.get("sandbox_mode") not in ALLOWED_SANDBOX:
                error("invalid-sandbox", "sandbox_mode must be read-only or workspace-write", path + ".sandbox_mode")
            for key in ("profile", "mission", "inputs", "outputs", "stop_conditions", "escalation_conditions"):
                if key not in agent or agent[key] in (None, "", []):
                    error("incomplete-agent-contract", f"agent.{key} must be defined", path + f".{key}")

    tasks_raw = data.get("tasks")
    tasks: dict[str, dict[str, Any]] = {}
    if not isinstance(tasks_raw, list) or not tasks_raw:
        error("invalid-tasks", "tasks must be a non-empty array", "$.tasks")
    else:
        for i, task in enumerate(tasks_raw):
            path = f"$.tasks[{i}]"
            if not isinstance(task, dict):
                error("invalid-task-node", "task node must be an object", path)
                continue
            task_id = task.get("id")
            if not isinstance(task_id, str) or not task_id:
                error("invalid-task-id", "task.id is required", path + ".id")
                continue
            if task_id in tasks:
                error("duplicate-task", f"duplicate task id: {task_id}", path + ".id")
            tasks[task_id] = task
            agent_id = task.get("agent_id")
            if agent_id not in agents:
                error("unknown-agent", f"task references unknown agent: {agent_id}", path + ".agent_id")
            if not isinstance(task.get("depends_on"), list):
                error("invalid-dependencies", "depends_on must be an array", path + ".depends_on")
            for key in ("objective", "acceptance_criteria", "output_contract"):
                if not task.get(key):
                    error("incomplete-task-contract", f"task.{key} is required", path + f".{key}")
            write_scope = task.get("write_scope", [])
            if not isinstance(write_scope, list):
                error("invalid-write-scope", "write_scope must be an array", path + ".write_scope")
            elif write_scope and agent_id in agents and agents[agent_id].get("sandbox_mode") != "workspace-write":
                error("readonly-writer", f"read-only agent {agent_id} has write_scope", path + ".write_scope")
            timeout = task.get("timeout_seconds")
            if not isinstance(timeout, int) or isinstance(timeout, bool) or timeout <= 0:
                error("invalid-timeout", "timeout_seconds must be a positive integer", path + ".timeout_seconds")
            retries = task.get("max_retries")
            if not isinstance(retries, int) or isinstance(retries, bool) or not 0 <= retries <= 5:
                error("invalid-retries", "max_retries must be an integer 0..5", path + ".max_retries")

    for task_id, task in tasks.items():
        for dep in task.get("depends_on", []):
            if dep not in tasks:
                error("unknown-dependency", f"task {task_id} depends on unknown task {dep}", f"$.tasks[{task_id}].depends_on")
            if dep == task_id:
                error("self-dependency", f"task {task_id} depends on itself", f"$.tasks[{task_id}].depends_on")

    closures: dict[str, set[str]] = {}
    if tasks:
        try:
            closures = transitive_dependencies(tasks)
        except RuntimeError as exc:
            error("dag-cycle", f"cycle detected involving task {exc}", "$.tasks")

    task_items = list(tasks.items())
    allow_overlap = bool(topology.get("allow_parallel_write_overlap", False))
    for i, (left_id, left) in enumerate(task_items):
        left_scope = left.get("write_scope", []) if isinstance(left.get("write_scope", []), list) else []
        if not left_scope:
            continue
        for right_id, right in task_items[i + 1:]:
            right_scope = right.get("write_scope", []) if isinstance(right.get("write_scope", []), list) else []
            if not right_scope:
                continue
            ordered = left_id in closures.get(right_id, set()) or right_id in closures.get(left_id, set())
            if not ordered and has_path_overlap(left_scope, right_scope) and not allow_overlap:
                error("parallel-write-overlap", f"parallel tasks {left_id} and {right_id} have overlapping write scopes", "$.tasks")

    gates_raw = data.get("gates")
    gates: list[dict[str, Any]] = []
    if not isinstance(gates_raw, list):
        error("invalid-gates", "gates must be an array", "$.gates")
    else:
        gate_ids: set[str] = set()
        for i, gate in enumerate(gates_raw):
            path = f"$.gates[{i}]"
            if not isinstance(gate, dict):
                error("invalid-gate", "gate must be an object", path)
                continue
            gates.append(gate)
            gate_id = gate.get("id")
            if not gate_id:
                error("invalid-gate-id", "gate.id is required", path + ".id")
            elif gate_id in gate_ids:
                error("duplicate-gate", f"duplicate gate id: {gate_id}", path + ".id")
            gate_ids.add(gate_id)
            gate_type = gate.get("type")
            if gate_type not in ALLOWED_GATE_TYPES:
                error("invalid-gate-type", f"unsupported gate type: {gate_type}", path + ".type")
            for task_id in gate.get("after_tasks", []):
                if task_id not in tasks:
                    error("unknown-gate-task", f"gate references unknown task: {task_id}", path + ".after_tasks")
            if gate_type == "command" and not gate.get("command"):
                error("missing-command", "command gate requires command", path + ".command")
            if gate_type == "independent-review":
                reviewer = gate.get("reviewer_agent_id")
                if reviewer not in agents:
                    error("unknown-reviewer", f"unknown reviewer agent: {reviewer}", path + ".reviewer_agent_id")
                elif agents[reviewer].get("sandbox_mode") != "read-only":
                    error("reviewer-not-readonly", "independent reviewer must be read-only", path + ".reviewer_agent_id")
                implementers = {tasks[t].get("agent_id") for t in gate.get("after_tasks", []) if t in tasks}
                if reviewer in implementers:
                    error("self-review", "independent reviewer cannot review its own implementation task", path + ".reviewer_agent_id")

    risk = profile.get("risk") if isinstance(profile.get("risk"), int) else None
    uncertainty = profile.get("uncertainty") if isinstance(profile.get("uncertainty"), int) else None
    coupling = profile.get("coupling") if isinstance(profile.get("coupling"), int) else None
    verifiability = profile.get("verifiability") if isinstance(profile.get("verifiability"), int) else None
    gate_types = {g.get("type") for g in gates}

    if risk is not None and risk >= 2 and "independent-review" not in gate_types:
        error("missing-independent-review", "risk >= 2 requires an independent-review gate", "$.gates")
    if risk is not None and risk >= 3 and "human-approval" not in gate_types:
        error("missing-human-approval", "risk >= 3 requires a human-approval gate", "$.gates")
    if uncertainty is not None and uncertainty >= 3:
        has_explorer = any("explor" in str(a.get("profile", "")).lower() for a in agents.values())
        if not has_explorer:
            warn("missing-explorer", "uncertainty >= 3 normally requires an explorer role", "$.agents")
    if coupling is not None and coupling >= 3 and topology.get("write_isolation") != "single-writer":
        warn("high-coupling-isolation", "coupling >= 3 should normally use single-writer", "$.topology.write_isolation")
    if verifiability is not None and verifiability <= 1 and topology.get("max_threads", 1) > 2:
        warn("low-verifiability-concurrency", "low verifiability should reduce max_threads", "$.topology.max_threads")

    budget = data.get("budget")
    if not isinstance(budget, dict):
        error("invalid-budget", "budget must be an object", "$.budget")
    else:
        max_agents = budget.get("max_agents")
        if not isinstance(max_agents, int) or isinstance(max_agents, bool) or max_agents < 1:
            error("invalid-max-agents", "budget.max_agents must be a positive integer", "$.budget.max_agents")
        elif len(agents) > max_agents:
            error("agent-budget-exceeded", f"spec defines {len(agents)} agents but budget.max_agents is {max_agents}", "$.budget.max_agents")
        if topology.get("max_threads") and isinstance(max_agents, int) and topology.get("max_threads") > max_agents:
            error("thread-budget-exceeded", "topology.max_threads cannot exceed budget.max_agents", "$.topology.max_threads")

    failure = data.get("failure_policy")
    if not isinstance(failure, dict):
        error("invalid-failure-policy", "failure_policy must be an object", "$.failure_policy")
    else:
        for key in ("retryable_errors", "non_retryable_errors", "max_total_retries", "on_conflict", "on_ambiguous_acceptance", "preserve_workspace_on_failure"):
            if key not in failure:
                error("incomplete-failure-policy", f"failure_policy.{key} is required", f"$.failure_policy.{key}")

    if not isinstance(data.get("deliverables"), list) or not data.get("deliverables"):
        error("invalid-deliverables", "deliverables must be a non-empty array", "$.deliverables")

    return findings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("spec", type=Path)
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = parser.parse_args()
    try:
        data = load(args.spec)
        findings = validate(data)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors = [f for f in findings if f.level == "error"]
    warnings = [f for f in findings if f.level == "warning"]
    result = {
        "valid": not errors and (not args.strict or not warnings),
        "errors": len(errors),
        "warnings": len(warnings),
        "findings": [f.as_dict() for f in findings],
    }
    if args.json_output:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if not findings:
            print(f"VALID: {args.spec}")
        else:
            for f in findings:
                print(f"{f.level.upper()} {f.code} {f.path}: {f.message}")
            print(f"SUMMARY: errors={len(errors)} warnings={len(warnings)}")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
