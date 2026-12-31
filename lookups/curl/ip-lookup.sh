#!/usr/bin/env bash
# Which company is behind an IP address? 20 credits, free when no company is found.
# Usage: ./ip-lookup.sh 193.8.9.0
set -euo pipefail

curl --silent --show-error --get "https://api.leadboxer.com/v1/ip-lookup" \
  --data-urlencode "ip=${1:-193.8.9.0}" \
  -H "x-api-key: $LEADBOXER_API_KEY"
