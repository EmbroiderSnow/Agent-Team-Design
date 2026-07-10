#!/usr/bin/env python3
"""Score an agent-team workload profile and recommend a bounded topology."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

DIMENSIONS = (
    "decomposability",
    "coupling",
    "uncertainty",
    "risk",
    "verifiability",
    "repetition",
)


def load_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"input file not found: {path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}")
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")
    return data


def validate_profile(data: dict[str, Any]) -> dict[str, int]:
    raw = data.get("workload_profile", data.get("dimensions", data))
    if not isinstance(raw, dict):
        raise ValueError("workload_profile/dimensions must be an object")
    profile: dict[str, int] = {}
    for key in DIMENSIONS:
        value = raw.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 4:
            raise ValueError(f"{key} must be an integer from 0 to 4")
        profile[key] = value
    return profile


def recommend(profile: dict[str, int], item_count: int) -> dict[str, Any]:
    d = profile["decomposability"]
    c = profile["coupling"]
    u = profile["uncertainty"]
    r = profile["risk"]
    v = profile["verifiability"]
    rep = profile["repetition"]

    reasons: list[str] = []
    if rep >= 3 and item_count >= 10 and c <= 2:
        topology = "batch-workers"
        reasons.append("大量同构条目适合有界批处理")
    elif r >= 3:
        topology = "high-risk-gated"
        reasons.append("高风险任务需要独立审查和人工审批")
    elif u >= 3:
        topology = "explore-plan-execute"
        reasons.append("高不确定性要求先进行只读探索")
    elif d >= 3 and c <= 1 and v >= 2:
        topology = "parallel-specialists"
        reasons.append("任务可拆分、耦合低且可客观验证")
    elif r >= 2:
        topology = "generate-review-revise"
        reasons.append("中等风险需要实现与审查分离")
    elif d <= 1 and r <= 1 and u <= 1:
        topology = "single-agent"
        reasons.append("任务原子、低风险且边界清楚")
    else:
        topology = "plan-execute-review"
        reasons.append("使用保守的计划、执行、审查流水线")

    if c >= 3:
        reasons.append("高耦合：禁止并行 Writer")
    if v <= 1:
        reasons.append("可验证性弱：降低自治和并发")

    if topology == "single-agent":
        max_agents, max_threads, write_isolation = 1, 1, "single-writer"
    elif topology == "parallel-specialists":
        max_agents = min(5, max(3, d + 1))
        max_threads = min(4, max_agents)
        write_isolation = "path-ownership"
    elif topology == "batch-workers":
        max_agents, max_threads, write_isolation = 6, 4, "worktree-per-worker"
    elif topology == "high-risk-gated":
        max_agents, max_threads, write_isolation = 5, 3, "path-ownership"
    else:
        max_agents, max_threads, write_isolation = 4, 3, "path-ownership"

    if c >= 3 or v <= 1:
        max_threads = min(max_threads, 2)
    if c >= 3:
        write_isolation = "single-writer"

    autonomy = "human-gated" if r >= 3 else "supervised" if r >= 2 or v <= 1 else "bounded-autonomous"
    cost_index = d + u + r + rep
    cost_class = "high" if cost_index >= 11 else "medium" if cost_index >= 6 else "low"

    return {
        "topology": topology,
        "reasons": reasons,
        "coordination": {
            "max_agents": max_agents,
            "max_threads": max_threads,
            "max_depth": 1,
            "write_isolation": write_isolation,
        },
        "recommended_autonomy": autonomy,
        "cost_class": cost_class,
        "required_controls": {
            "exploration_wave": u >= 3,
            "independent_review": r >= 2,
            "human_approval": r >= 3,
            "deterministic_gates": v >= 1,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path, help="JSON workload profile")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--item-count", type=int, default=1)
    args = parser.parse_args()
    try:
        data = load_json(args.input)
        profile = validate_profile(data)
        result = {"workload_profile": profile, "recommendation": recommend(profile, args.item_count)}
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
