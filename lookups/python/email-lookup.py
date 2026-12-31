"""Who is behind a work email? 50 credits, free when no one is found.

Usage: python email-lookup.py jane@example.com
"""
import os
import sys

import requests

email = sys.argv[1]

response = requests.post(
    "https://api.leadboxer.com/v1/email-lookup",
    json={"email": email},
    headers={"x-api-key": os.environ["LEADBOXER_API_KEY"]},
    timeout=30,
)
if response.status_code == 404:
    sys.exit("No profile found. Nothing was charged.")
response.raise_for_status()
result = response.json()

print(result.get("fullName"))
print(result.get("headline"))
print(result.get("location"))
