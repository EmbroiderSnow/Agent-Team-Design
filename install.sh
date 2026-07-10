#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCOPE="user"
TARGET=""
APPLY_AGENTS_MD=0
TIMESTAMP="$(date +%Y%m%d%H%M%S)"

usage() {
  cat <<'EOF'
Usage: ./install.sh [--scope user|project|plugin] [--target PATH] [--apply-agents-md]

  --scope user       Install skills and custom agents for the current user (default)
  --scope project    Install into a repository; requires --target or uses current directory
  --scope plugin     Register as a local personal Codex plugin marketplace entry
  --apply-agents-md  Project scope only: insert/update managed block in AGENTS.md
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope) SCOPE="${2:-}"; shift 2 ;;
    --target) TARGET="${2:-}"; shift 2 ;;
    --apply-agents-md) APPLY_AGENTS_MD=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage; exit 2 ;;
  esac
done

backup_and_copy_dir() {
  local src="$1" dest="$2"
  if [[ -e "$dest" ]]; then
    mv "$dest" "${dest}.bak-agent-team-${TIMESTAMP}"
    echo "Backup: ${dest}.bak-agent-team-${TIMESTAMP}"
  fi
  mkdir -p "$(dirname "$dest")"
  cp -R "$src" "$dest"
  echo "Installed: $dest"
}

install_skills() {
  local base="$1"
  mkdir -p "$base"
  for skill in "$ROOT"/skills/*; do
    [[ -d "$skill" ]] || continue
    backup_and_copy_dir "$skill" "$base/$(basename "$skill")"
  done
}

install_agents() {
  local base="$1"
  mkdir -p "$base"
  for agent in "$ROOT"/templates/project/.codex/agents/*.toml; do
    local dest="$base/$(basename "$agent")"
    if [[ -f "$dest" ]]; then
      cp "$dest" "${dest}.bak-agent-team-${TIMESTAMP}"
      echo "Backup: ${dest}.bak-agent-team-${TIMESTAMP}"
    fi
    cp "$agent" "$dest"
    echo "Installed: $dest"
  done
}

case "$SCOPE" in
  user)
    HOME_DIR="${HOME:?HOME is not set}"
    install_skills "$HOME_DIR/.agents/skills"
    install_agents "$HOME_DIR/.codex/agents"
    backup_and_copy_dir "$ROOT/tools" "$HOME_DIR/.codex/agent-team-workflow"
    mkdir -p "$HOME_DIR/.codex/agent-team-workflow/examples"
    cp -R "$ROOT/examples/." "$HOME_DIR/.codex/agent-team-workflow/examples/"
    python3 "$ROOT/tools/merge_codex_config.py" "$HOME_DIR/.codex/config.toml"
    echo "User installation complete. Start a new Codex session."
    ;;
  project)
    TARGET="${TARGET:-.}"
    TARGET="$(cd "$TARGET" && pwd)"
    install_skills "$TARGET/.agents/skills"
    install_agents "$TARGET/.codex/agents"
    backup_and_copy_dir "$ROOT/tools" "$TARGET/.codex/agent-team-workflow"
    mkdir -p "$TARGET/agent-team"
    cp -R "$ROOT/templates/project/agent-team/." "$TARGET/agent-team/"
    cp "$ROOT/templates/project/AGENTS.agent-team-snippet.md" "$TARGET/AGENTS.agent-team-snippet.md"
    python3 "$ROOT/tools/merge_codex_config.py" "$TARGET/.codex/config.toml"
    if [[ "$APPLY_AGENTS_MD" -eq 1 ]]; then
      python3 "$ROOT/tools/apply_agents_block.py" "$TARGET/AGENTS.md" "$ROOT/templates/project/AGENTS.agent-team-snippet.md"
    fi
    echo "Project installation complete: $TARGET"
    echo "Start Codex from this repository in a new session."
    ;;
  plugin)
    HOME_DIR="${HOME:?HOME is not set}"
    DEST="$HOME_DIR/.codex/plugins/codex-agent-team-workflow"
    backup_and_copy_dir "$ROOT" "$DEST"
    python3 "$ROOT/tools/merge_marketplace.py" "$HOME_DIR/.agents/plugins/marketplace.json"
    echo "Plugin registered. Open /plugins in Codex, install Codex Agent Team Workflow, then start a new session."
    echo "For custom agents, also run: $ROOT/install.sh --scope user"
    ;;
  *)
    echo "Invalid scope: $SCOPE" >&2
    usage
    exit 2
    ;;
esac
