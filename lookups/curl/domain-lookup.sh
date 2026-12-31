#!/usr/bin/env bash
# Company details for a domain. 10 credits, free when the domain is not found.
# Usage: ./domain-lookup.sh leadboxer.com
set -euo pipefail

curl --silent --show-error --get "https://api.leadboxer.com/v1/domain-lookup" \
  --data-urlencode "domain=${1:-leadboxer.com}" \
  -H "x-api-key: $LEADBOXER_API_KEY"
