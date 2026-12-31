#!/usr/bin/env bash
# The work email of one person. 25 credits, free when no email is found.
# Usage: ./persona-email-lookup.sh https://www.linkedin.com/in/janedoe
set -euo pipefail

curl --silent --show-error -X POST "https://api.leadboxer.com/v1/persona-email-lookup" \
  -H "x-api-key: $LEADBOXER_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"linkedinUrl\": \"$1\"}"
