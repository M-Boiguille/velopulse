#!/usr/bin/env bash
set -euo pipefail

# Wrapper : exécute `gh` en tant que GitHub App mentor.
# Usage : ./scripts/mentor-gh.sh pr review 12 -R owner/repo --approve --body-file review.md

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
token="$("$SCRIPT_DIR/github-app-token.sh")"

GH_TOKEN="$token" exec gh "$@"
