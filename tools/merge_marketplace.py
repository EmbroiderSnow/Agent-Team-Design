#!/usr/bin/env python3
"""Safely add the local Agent Team plugin to a personal Codex marketplace."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

PLUGIN = {
    "name": "codex-agent-team-workflow",
    "source": {"source": "local", "path": "./.codex/plugins/codex-agent-team-workflow"},
    "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
    "category": "Productivity",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("marketplace", type=Path)
    args = parser.parse_args()
    path = args.marketplace
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        original = path.read_text(encoding="utf-8")
        try:
            data: dict[str, Any] = json.loads(original)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"ERROR: existing marketplace is invalid JSON: {exc}")
        backup = path.with_suffix(path.suffix + ".bak-agent-team")
        backup.write_text(original, encoding="utf-8")
        print(f"backup: {backup}")
    else:
        data = {"name": "personal-plugins", "interface": {"displayName": "Personal Plugins"}, "plugins": []}
    plugins = data.setdefault("plugins", [])
    if not isinstance(plugins, list):
        raise SystemExit("ERROR: marketplace.plugins must be an array")
    plugins[:] = [p for p in plugins if not (isinstance(p, dict) and p.get("name") == PLUGIN["name"])]
    plugins.append(PLUGIN)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"updated: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
