#!/usr/bin/env bash
# Installs the toon skill into a local AI coding agent's skill/instruction
# directory. Safe to re-run (overwrites a previous install of the same name).
set -euo pipefail

SKILL_NAME="toon"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCOPE="user"   # user | project
TARGET=""      # explicit override

usage() {
  cat <<EOF
Usage: ./install.sh [--project] [--target DIR]

  --project      Install into ./.claude/skills/${SKILL_NAME} (current repo only)
                 instead of the default ~/.claude/skills/${SKILL_NAME} (all repos).
  --target DIR   Install into a custom directory instead (any tool whose
                 config format Claude reads from a plain folder of files).

Examples:
  ./install.sh                 # personal install, available in every project
  ./install.sh --project       # this project only, commit .claude/ to share with a team
  ./install.sh --target ~/.config/some-agent/skills/toon
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --project) SCOPE="project"; shift ;;
    --target) TARGET="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1"; usage; exit 1 ;;
  esac
done

if [[ -z "$TARGET" ]]; then
  if [[ "$SCOPE" == "project" ]]; then
    TARGET="$(pwd)/.claude/skills/${SKILL_NAME}"
  else
    TARGET="${HOME}/.claude/skills/${SKILL_NAME}"
  fi
fi

mkdir -p "$TARGET"
cp -R "$SCRIPT_DIR/SKILL.md" "$SCRIPT_DIR/references" "$SCRIPT_DIR/scripts" "$TARGET/"
chmod +x "$TARGET/scripts/to_toon.py" 2>/dev/null || true

echo "Installed toon skill -> $TARGET"
echo
echo "Claude Code / Claude Desktop: pick this up automatically on next launch."
echo
echo "IDE agents without a native skills folder (Cursor, Windsurf, Copilot Chat, etc.):"
echo "  point the agent's custom-instructions / rules file at $TARGET/SKILL.md,"
echo "  e.g. add a line like: 'Follow the workflow in $TARGET/SKILL.md when asked to"
echo "  compress or /toon a prompt.' See README.md for tool-specific notes."
