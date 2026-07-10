#!/usr/bin/env python3
"""Safely add missing [agents] settings to a Codex config.toml without overwriting values."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

DEFAULTS = {
    "max_threads": "4",
    "max_depth": "1",
    "job_max_runtime_seconds": "1200",
    "interrupt_message": "true",
}
SECTION_RE = re.compile(r"^\s*\[([^]]+)\]\s*(?:#.*)?$")
KEY_RE = re.compile(r"^\s*([A-Za-z0-9_.-]+)\s*=")


def merge(path: Path) -> list[str]:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        lines = ["[agents]\n"] + [f"{k} = {v}\n" for k, v in DEFAULTS.items()]
        path.write_text("".join(lines), encoding="utf-8")
        return [f"created {path}"] + [f"added agents.{k}" for k in DEFAULTS]

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    section_start = None
    section_end = len(lines)
    for i, line in enumerate(lines):
        m = SECTION_RE.match(line.rstrip("\n"))
        if not m:
            continue
        section = m.group(1).strip()
        if section == "agents":
            section_start = i
            for j in range(i + 1, len(lines)):
                if SECTION_RE.match(lines[j].rstrip("\n")):
                    section_end = j
                    break
            break

    changes: list[str] = []
    if section_start is None:
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        if lines and lines[-1].strip():
            lines.append("\n")
        lines.append("[agents]\n")
        for key, value in DEFAULTS.items():
            lines.append(f"{key} = {value}\n")
            changes.append(f"added agents.{key}")
    else:
        present: set[str] = set()
        for line in lines[section_start + 1:section_end]:
            m = KEY_RE.match(line)
            if m:
                present.add(m.group(1))
        additions = [f"{key} = {value}\n" for key, value in DEFAULTS.items() if key not in present]
        for key in DEFAULTS:
            if key not in present:
                changes.append(f"added agents.{key}")
        lines[section_end:section_end] = additions

    if changes:
        backup = path.with_suffix(path.suffix + ".bak-agent-team")
        backup.write_text(text, encoding="utf-8")
        path.write_text("".join(lines), encoding="utf-8")
        changes.insert(0, f"backup: {backup}")
    else:
        changes.append("no config changes required")
    return changes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    for item in merge(args.config):
        print(item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
