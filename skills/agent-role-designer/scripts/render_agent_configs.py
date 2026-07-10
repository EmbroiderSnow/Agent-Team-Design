#!/usr/bin/env python3
"""Render project-scoped Codex custom-agent TOML files from a Team Spec."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def toml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def safe_name(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", value).strip("-").lower()
    return cleaned or "agent"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("spec", type=Path)
    parser.add_argument("--out-dir", type=Path, default=Path(".codex/agents/generated"))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    try:
        data: dict[str, Any] = json.loads(args.spec.read_text(encoding="utf-8"))
        agents = data["agents"]
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        print(f"ERROR: cannot load team spec: {exc}", file=sys.stderr)
        return 2
    if not isinstance(agents, list):
        print("ERROR: agents must be an array", file=sys.stderr)
        return 2
    args.out_dir.mkdir(parents=True, exist_ok=True)
    written = 0
    for agent in agents:
        agent_id = str(agent.get("id", "agent"))
        path = args.out_dir / f"{safe_name(agent_id)}.toml"
        if path.exists() and not args.force:
            print(f"SKIP: {path} exists (use --force)")
            continue
        mission = str(agent.get("mission", "Execute the assigned bounded task."))
        inputs = "\n".join(f"- {x}" for x in agent.get("inputs", []))
        outputs = "\n".join(f"- {x}" for x in agent.get("outputs", []))
        stops = "\n".join(f"- {x}" for x in agent.get("stop_conditions", []))
        escalations = "\n".join(f"- {x}" for x in agent.get("escalation_conditions", []))
        instructions = f"""Mission:\n{mission}\n\nRequired inputs:\n{inputs}\n\nRequired outputs:\n{outputs}\n\nStop conditions:\n{stops}\n\nEscalation conditions:\n{escalations}\n\nFollow repository AGENTS.md. Stay within the assigned task and file ownership. Return an agent-result-v1 structure with status, summary, evidence, changes, validation, risks, assumptions, and recommended_next_action."""
        content = "\n".join([
            f"name = {toml_string(agent_id)}",
            f"description = {toml_string(mission[:240])}",
            f"sandbox_mode = {toml_string(str(agent.get('sandbox_mode', 'read-only')))}",
            f"developer_instructions = {toml_string(instructions)}",
            "",
        ])
        path.write_text(content, encoding="utf-8")
        print(f"WRITE: {path}")
        written += 1
    print(f"Rendered {written} agent configuration file(s). Start a new Codex session to load them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
