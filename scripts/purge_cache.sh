#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: ./scripts/purge_cache.sh <zone_id> <api_token> [url ...]"
  exit 1
fi

ZONE_ID="$1"
API_TOKEN="$2"
shift 2

if [[ $# -eq 0 ]]; then
  PAYLOAD='{"purge_everything":true}'
else
  URLS_JSON=$(printf '%s\n' "$@" | python3 -c 'import json,sys; print(json.dumps([x.strip() for x in sys.stdin if x.strip()]))')
  PAYLOAD="{\"files\":${URLS_JSON}}"
fi

curl -sS -X POST "https://api.cloudflare.com/client/v4/zones/${ZONE_ID}/purge_cache" \
  -H "Authorization: Bearer ${API_TOKEN}" \
  -H "Content-Type: application/json" \
  --data "${PAYLOAD}"

echo "Cache purge request submitted."
