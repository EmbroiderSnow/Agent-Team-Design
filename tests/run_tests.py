#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable


def run(*args: str, expected: int = 0) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(args, cwd=ROOT, text=True, capture_output=True)
    if proc.returncode != expected:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        raise AssertionError(f"command returned {proc.returncode}, expected {expected}: {' '.join(args)}")
    return proc


def test_valid_examples() -> None:
    for rel in [
        "examples/small-feature/team-spec.json",
        "examples/cross-module-feature/team-spec.json",
        "examples/high-risk-migration/team-spec.json",
    ]:
        proc = run(PYTHON, "tools/validate_team_spec.py", rel, "--strict")
        assert "VALID" in proc.stdout, proc.stdout


def test_invalid_fixtures() -> None:
    cases = {
        "tests/fixtures/invalid-overlap.json": "parallel-write-overlap",
        "tests/fixtures/invalid-cycle.json": "dag-cycle",
        "tests/fixtures/invalid-high-risk-no-approval.json": "missing-human-approval",
    }
    for rel, code in cases.items():
        proc = run(PYTHON, "tools/validate_team_spec.py", rel, "--json", expected=1)
        data = json.loads(proc.stdout)
        assert any(f["code"] == code for f in data["findings"]), (rel, data)


def test_workload_router() -> None:
    profiles = [
        ({"decomposability": 1, "coupling": 1, "uncertainty": 1, "risk": 1, "verifiability": 3, "repetition": 0}, "single-agent", 1),
        ({"decomposability": 4, "coupling": 1, "uncertainty": 1, "risk": 1, "verifiability": 3, "repetition": 1}, "parallel-specialists", 1),
        ({"decomposability": 2, "coupling": 3, "uncertainty": 3, "risk": 3, "verifiability": 3, "repetition": 1}, "high-risk-gated", 1),
        ({"decomposability": 4, "coupling": 1, "uncertainty": 1, "risk": 1, "verifiability": 3, "repetition": 4}, "batch-workers", 20),
    ]
    with tempfile.TemporaryDirectory() as td:
        for i, (profile, expected_topology, item_count) in enumerate(profiles):
            path = Path(td) / f"p{i}.json"
            path.write_text(json.dumps(profile), encoding="utf-8")
            proc = run(PYTHON, "tools/score_workload.py", str(path), "--item-count", str(item_count))
            result = json.loads(proc.stdout)
            assert result["recommendation"]["topology"] == expected_topology, result
            assert result["recommendation"]["coordination"]["max_depth"] == 1


def test_render_configs() -> None:
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "agents"
        run(PYTHON, "tools/render_agent_configs.py", "examples/cross-module-feature/team-spec.json", "--out-dir", str(out))
        files = list(out.glob("*.toml"))
        assert len(files) == 5
        text = files[0].read_text(encoding="utf-8")
        assert "developer_instructions" in text and "sandbox_mode" in text


def test_project_install() -> None:
    if sys.platform.startswith("win") or shutil.which("bash") is None:
        return
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "repo"
        target.mkdir()
        run("bash", "install.sh", "--scope", "project", "--target", str(target), "--apply-agents-md")
        assert (target / ".agents/skills/agent-team-designer/SKILL.md").exists()
        assert (target / ".codex/agents/independent-reviewer.toml").exists()
        assert (target / ".codex/config.toml").exists()
        assert "BEGIN CODEX AGENT TEAM WORKFLOW" in (target / "AGENTS.md").read_text(encoding="utf-8")


def main() -> int:
    tests = [test_valid_examples, test_invalid_fixtures, test_workload_router, test_render_configs, test_project_install]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"PASS all {len(tests)} test groups")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
