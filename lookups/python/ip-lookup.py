"""Which company is behind an IP address? 20 credits, free when no company is found.

Usage: python ip-lookup.py 193.8.9.0
"""
import os
import sys

import requests

ip = sys.argv[1] if len(sys.argv) > 1 else "193.8.9.0"

response = requests.get(
    "https://api.leadboxer.com/v1/ip-lookup",
    params={"ip": ip},
    headers={"x-api-key": os.environ["LEADBOXER_API_KEY"]},
    timeout=30,
)
if response.status_code == 404:
    sys.exit("No company found, or only an internet provider. Nothing was charged.")
response.raise_for_status()
result = response.json()

if not result.get("ipDomain"):
    sys.exit("No company found, or only an internet provider. Nothing was charged.")
print(result.get("ipOrganization"))
print(result.get("ipDomain"))
print(result.get("ipUsageType"))
