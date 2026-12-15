#!/usr/bin/env bash
set -euo pipefail

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/velopulse"
ENV_FILE="$CONFIG_DIR/mentor.env"
if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  . "$ENV_FILE"
  set +a
fi

: "${MENTOR_APP_ID:?MENTOR_APP_ID manquant (voir docs/GITHUB_APP.md)}"
: "${MENTOR_APP_INSTALLATION_ID:?MENTOR_APP_INSTALLATION_ID manquant}"
: "${MENTOR_APP_PRIVATE_KEY:?MENTOR_APP_PRIVATE_KEY (chemin du .pem) manquant}"

[[ -f "$MENTOR_APP_PRIVATE_KEY" ]] || { echo "clé privée introuvable: $MENTOR_APP_PRIVATE_KEY" >&2; exit 1; }

b64url() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }

now=$(date +%s)
iat=$((now - 60))
exp=$((now + 540))

header='{"alg":"RS256","typ":"JWT"}'
payload=$(printf '{"iat":%s,"exp":%s,"iss":"%s"}' "$iat" "$exp" "$MENTOR_APP_ID")

signing_input="$(printf '%s' "$header" | b64url).$(printf '%s' "$payload" | b64url)"
signature=$(printf '%s' "$signing_input" | openssl dgst -sha256 -sign "$MENTOR_APP_PRIVATE_KEY" | b64url)
jwt="$signing_input.$signature"

token=$(curl -fsS -X POST \
  -H "Authorization: Bearer $jwt" \
  -H "Accept: application/vnd.github+json" \
  "https://api.github.com/app/installations/$MENTOR_APP_INSTALLATION_ID/access_tokens" \
  | jq -r '.token')

[[ -n "$token" && "$token" != "null" ]] || { echo "échec d'obtention du token d'installation" >&2; exit 1; }
printf '%s' "$token"
