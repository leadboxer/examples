"""Company details for a domain. 10 credits, free when the domain is not found.

Usage: python domain-lookup.py leadboxer.com
"""
import os
import sys

import requests

domain = sys.argv[1] if len(sys.argv) > 1 else "leadboxer.com"

response = requests.get(
    "https://api.leadboxer.com/v1/domain-lookup",
    params={"domain": domain},
    headers={"x-api-key": os.environ["LEADBOXER_API_KEY"]},
    timeout=30,
)
if response.status_code == 404:
    sys.exit("Domain not found. Nothing was charged.")
response.raise_for_status()
result = response.json()

print(result.get("organizationName"))
print(result.get("organizationIndustryName"))
print(result.get("organizationEmployeeCountRangeName"))
