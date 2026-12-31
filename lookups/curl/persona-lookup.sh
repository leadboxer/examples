#!/usr/bin/env bash
# Who has this job title at a company? 10 credits, free when no one is found.
# Usage: ./persona-lookup.sh example.com "Head of Marketing"
set -euo pipefail

curl --silent --show-error -X POST "https://api.leadboxer.com/v1/persona-lookup" \
  -H "x-api-key: $LEADBOXER_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"domain\": \"$1\", \"jobTitles\": [\"$2\"], \"limit\": 5}"
