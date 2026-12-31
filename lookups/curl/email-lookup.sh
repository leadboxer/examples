#!/usr/bin/env bash
# Who is behind a work email? 50 credits, free when no one is found.
# Usage: ./email-lookup.sh jane@example.com
set -euo pipefail

curl --silent --show-error -X POST "https://api.leadboxer.com/v1/email-lookup" \
  -H "x-api-key: $LEADBOXER_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"$1\"}"
