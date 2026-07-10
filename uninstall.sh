#!/usr/bin/env bash
set -euo pipefail
SCOPE="user"
TARGET=""
SKILLS=(agent-team-designer agent-team-runner workload-profiler team-topology-designer agent-role-designer workflow-dag-designer stability-test-designer workflow-auditor workflow-retrospective)
AGENTS=(workload-analyst architecture-explorer topology-planner implementation-worker test-engineer independent-reviewer security-reviewer integration-owner workflow-auditor)

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope) SCOPE="${2:-}"; shift 2 ;;
    --target) TARGET="${2:-}"; shift 2 ;;
    -h|--help) echo "Usage: ./uninstall.sh --scope user|project|plugin [--target PATH]"; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

remove_known() {
  local root="$1"
  for skill in "${SKILLS[@]}"; do rm -rf "$root/.agents/skills/$skill"; done
  for agent in "${AGENTS[@]}"; do rm -f "$root/.codex/agents/$agent.toml"; done
  rm -rf "$root/.codex/agent-team-workflow"
  echo "Removed known Agent Team files from $root"
  echo "Existing config.toml values and AGENTS.md managed block were not removed."
}

case "$SCOPE" in
  user) remove_known "${HOME:?HOME is not set}" ;;
  project) TARGET="${TARGET:-.}"; TARGET="$(cd "$TARGET" && pwd)"; remove_known "$TARGET" ;;
  plugin) rm -rf "${HOME:?HOME is not set}/.codex/plugins/codex-agent-team-workflow"; echo "Plugin files removed; remove its marketplace entry manually if desired." ;;
  *) echo "Invalid scope: $SCOPE" >&2; exit 2 ;;
esac
