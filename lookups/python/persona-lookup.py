"""Who has this job title at a company? 10 credits, free when no one is found.

Usage: python persona-lookup.py example.com "Head of Marketing"
"""
import os
import sys

import requests

domain, job_title = sys.argv[1:3]

response = requests.post(
    "https://api.leadboxer.com/v1/persona-lookup",
    json={"domain": domain, "jobTitles": [job_title], "limit": 5},
    headers={"x-api-key": os.environ["LEADBOXER_API_KEY"]},
    timeout=30,
)
if response.status_code == 404:
    sys.exit("No one found. Nothing was charged.")
response.raise_for_status()
result = response.json()

for person in result["people"]:
    print(person["fullName"], "|", person["title"], "|", person["linkedinUrl"])
