#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "usage: $0 <pr-number> [--post <markdown-file>]"
  echo "  Sans --post : affiche le contexte de review (PR, checks, fichiers, body)."
  echo "  Avec --post : poste le fichier markdown en commentaire sur la PR."
  exit 1
}

[[ $# -lt 1 ]] && usage
pr="$1"
shift

if [[ "${1:-}" == "--post" ]]; then
  file="${2:?fichier markdown manquant}"
  [[ -f "$file" ]] || { echo "fichier introuvable: $file" >&2; exit 1; }
  gh pr comment "$pr" --body-file "$file"
  echo "Commentaire posté sur la PR #$pr (préfixe [Mentor-AI] attendu dans le contenu)."
  exit 0
fi

command -v gh >/dev/null || { echo "gh CLI introuvable" >&2; exit 1; }

echo "=================================================================="
gh pr view "$pr" --json number,title,state,author,headRefName,baseRefName,mergeable,additions,deletions,files,body \
  --jq '"PR #\(.number) — \(.title)\n" +
        "state=\(.state)  mergeable=\(.mergeable)\n" +
        "author=@\(.author.login)  \(.headRefName) -> \(.baseRefName)\n" +
        "+\(.additions) -\(.deletions)\n\n" +
        "## Fichiers\n" +
        ([.files[] | "\(.path)  (+\(.additions)/-\(.deletions))"] | join("\n")) +
        "\n\n## Body\n" + (.body // "")'
echo
echo "=================================================================="
echo "## Checks CI"
gh pr checks "$pr" 2>&1 || true
echo
echo "=================================================================="
echo "## Commits"
gh pr view "$pr" --json commits --jq '.commits[] | "- \(.messageHeadline) (\(.oid[0:7]))"' 2>/dev/null || true
echo
echo "Rappel DoD : voir docs/ROADMAP.md pour l'itération concernée."
