# LeadBoxer API examples

Small, working examples for the [LeadBoxer API](https://developers.leadboxer.com): find the company behind an IP address, enrich domains and work emails, find people at a company, and receive leads in real time.

Every example is tested on each change, and the IP and domain lookups run against the live API every week.

## Start

1. [Get a free API key](https://signup.leadboxer.com/?from=examples) by email. No card needed.
2. Put it in your environment, never in your code:

   ```bash
   export LEADBOXER_API_KEY="YOUR_API_KEY"
   ```

3. Run an example:

   ```bash
   ./lookups/curl/domain-lookup.sh leadboxer.com
   ```

## Lookups

| Lookup | You send | You get | Credits | |
| --- | --- | --- | --- | --- |
| IP | an IP address | the company, its domain, location and provider | 20 | [curl](lookups/curl/ip-lookup.sh) · [Python](lookups/python/ip-lookup.py) · [TypeScript](lookups/typescript/ip-lookup.ts) · [PHP](lookups/php/ip-lookup.php) |
| Domain | a company domain | industry, size, address, LinkedIn | 10 | [curl](lookups/curl/domain-lookup.sh) · [Python](lookups/python/domain-lookup.py) · [TypeScript](lookups/typescript/domain-lookup.ts) · [PHP](lookups/php/domain-lookup.php) |
| Email | a work email | the person: name, job title, location | 50 | [curl](lookups/curl/email-lookup.sh) · [Python](lookups/python/email-lookup.py) · [TypeScript](lookups/typescript/email-lookup.ts) · [PHP](lookups/php/email-lookup.php) |
| Persona | a domain and a job title | the people at that company | 10 | [curl](lookups/curl/persona-lookup.sh) · [Python](lookups/python/persona-lookup.py) · [TypeScript](lookups/typescript/persona-lookup.ts) · [PHP](lookups/php/persona-lookup.php) |
| Persona email | a LinkedIn address | the person's work email | 25 | [curl](lookups/curl/persona-email-lookup.sh) · [Python](lookups/python/persona-email-lookup.py) · [TypeScript](lookups/typescript/persona-email-lookup.ts) · [PHP](lookups/php/persona-email-lookup.php) |

A lookup that finds nothing is free. Python needs `pip install -r lookups/python/requirements.txt`. TypeScript runs directly on Node.js 22.18 or newer, without a build step.

## Starter projects

| Project | What it does |
| --- | --- |
| [Next.js](starters/nextjs-enrich-signup) | Adds company details to a new sign-up |
| [Cloudflare Worker](starters/cloudflare-worker-visitor-company) | Finds the company behind a visitor and passes it to your site |
| [Python, FastAPI](starters/fastapi-webhooks) | Receives LeadBoxer webhooks and checks their signature |

## Postman

Fork the collection from our [public Postman workspace](https://www.postman.com/leadboxer/leadboxer/overview), or import [postman/leadboxer.postman_collection.json](postman/leadboxer.postman_collection.json), and set the variable `apiKey`. The collection is made from the [API spec](https://api.leadboxer.com/v3/api-docs), has every call and is updated every day.

## Good to know

- **Call the API from your server.** Anyone can read a key in a web page or an app.
- **Reuse answers for up to 30 days**, then look them up again or delete them. That saves credits, and it is [the limit in our terms](https://developers.leadboxer.com/docs/using-api-data).
- **On a 429, wait** the number of seconds in the `Retry-After` header. See [rate limits](https://developers.leadboxer.com/docs/credits-rate-limits).
- **IP addresses and emails can be personal data.** Check that you have a legal basis before you look someone up.

Questions? [support@leadboxer.com](mailto:support@leadboxer.com)
