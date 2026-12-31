"""The work email of one person. 25 credits, free when no email is found.

Usage: python persona-email-lookup.py https://www.linkedin.com/in/janedoe
"""
import os
import sys

import requests

linkedin_url = sys.argv[1]

response = requests.post(
    "https://api.leadboxer.com/v1/persona-email-lookup",
    json={"linkedinUrl": linkedin_url},
    headers={"x-api-key": os.environ["LEADBOXER_API_KEY"]},
    timeout=30,
)
if response.status_code == 404:
    sys.exit("No email found. Nothing was charged.")
response.raise_for_status()
result = response.json()

print(result.get("email"))
