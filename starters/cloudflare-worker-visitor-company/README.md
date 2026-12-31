# Cloudflare Worker: find the company behind a visitor

Runs in front of your site and adds the visitor's company to each page request, so your site can show a fitting case study or tell sales.

```bash
npm install
cp .dev.vars.example .dev.vars   # fill in your key: https://signup.leadboxer.com/?from=examples-worker
npm run dev
```

Open http://localhost:8787/visitor-company. On your own computer the answer is usually empty, because the Worker sees a local address. Try another one:

```bash
curl http://localhost:8787/visitor-company -H "cf-connecting-ip: 193.8.9.0"
```

To put it online, uncomment `routes` in [`wrangler.jsonc`](wrangler.jsonc), fill in your domain, and run:

```bash
npx wrangler secret put LEADBOXER_API_KEY
npm run deploy
```

Your site then gets the headers `x-visitor-company` and `x-visitor-company-domain`. Decode them with `decodeURIComponent()`. Don't store pages that use them in a shared cache.

- 20 credits per company found. Answers are kept for 30 days, and "nothing found" for a day, in the cache of the Cloudflare location that handled the visit.
- The lookup may take 1.5 seconds at most. After that the page loads without it.
- Want the industry or size too? Send the domain to the [domain lookup](../../lookups/typescript/domain-lookup.ts).
- An IP address can be personal data. Check that you have a legal basis, and consent where needed, before you look up visitors. Remove the `/visitor-company` route if you don't use it: every new visitor who opens it costs credits.
