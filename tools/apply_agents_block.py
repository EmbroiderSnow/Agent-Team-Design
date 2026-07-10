#!/usr/bin/env python3
"""Insert or replace a managed Agent Team block in AGENTS.md."""
from __future__ import annotations

import argparse
from pathlib import Path

BEGIN = "<!-- BEGIN CODEX AGENT TEAM WORKFLOW -->"
END = "<!-- END CODEX AGENT TEAM WORKFLOW -->"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("agents_md", type=Path)
    parser.add_argument("snippet", type=Path)
    args = parser.parse_args()
    block = args.snippet.read_text(encoding="utf-8").strip()
    if BEGIN not in block or END not in block:
        raise SystemExit("ERROR: snippet is missing managed markers")
    path = args.agents_md
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    if BEGIN in old and END in old:
        start = old.index(BEGIN)
        end = old.index(END, start) + len(END)
        new = old[:start].rstrip() + "\n\n" + block + "\n" + old[end:].lstrip("\n")
    else:
        new = old.rstrip() + ("\n\n" if old.strip() else "") + block + "\n"
    if old != new:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            path.with_suffix(path.suffix + ".bak-agent-team").write_text(old, encoding="utf-8")
        path.write_text(new, encoding="utf-8")
        print(f"updated: {path}")
    else:
        print(f"unchanged: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
