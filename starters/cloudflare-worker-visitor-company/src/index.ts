/**
 * Finds the company behind a visitor and passes it to your site in request headers:
 *
 *   x-visitor-company, x-visitor-company-domain
 *
 * Open /visitor-company to see the answer for your own connection as JSON.
 *
 * An IP address can be personal data. Check that you have a legal basis, and consent where
 * that is required, before you look up visitors.
 */

interface Env {
  LEADBOXER_API_KEY: string;
}

interface Company {
  name: string;
  domain: string;
}

const HEADERS = ["x-visitor-company", "x-visitor-company-domain"];
const FOUND_SECONDS = 30 * 24 * 3600; // LeadBoxer answers may be kept for 30 days at most
const NOT_FOUND_SECONDS = 24 * 3600;

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    const url = new URL(request.url);
    const ip = request.headers.get("cf-connecting-ip");

    if (url.pathname === "/visitor-company") {
      return Response.json({ company: ip ? await findCompany(ip, env, ctx) : null }, { headers: { "cache-control": "no-store" } });
    }

    const headers = new Headers(request.headers);
    for (const name of HEADERS) headers.delete(name); // a visitor must not be able to set these

    // Look up page views only, not images, scripts and API calls.
    if (ip && request.method === "GET" && request.headers.get("sec-fetch-dest") === "document") {
      const company = await findCompany(ip, env, ctx);
      if (company) {
        // Header values must be plain ASCII. Read them with decodeURIComponent().
        headers.set("x-visitor-company", encodeURIComponent(company.name));
        headers.set("x-visitor-company-domain", encodeURIComponent(company.domain));
      }
    }
    return fetch(new Request(request, { headers }));
  },
};

/** 20 credits per company found, nothing otherwise. A stored answer is free. Never throws. */
export async function findCompany(ip: string, env: Env, ctx: ExecutionContext): Promise<Company | null> {
  try {
    const cacheKey = `https://visitor-company.internal/${encodeURIComponent(ip)}`;
    const cached = await caches.default.match(cacheKey);
    if (cached) return await cached.json();

    const response = await fetch(`https://api.leadboxer.com/v1/ip-lookup?ip=${encodeURIComponent(ip)}`, {
      headers: { "x-api-key": env.LEADBOXER_API_KEY },
      signal: AbortSignal.timeout(1_500), // your page is waiting
    });
    if (!response.ok && response.status !== 404) {
      console.error(`LeadBoxer answered ${response.status}`);
      return null; // not stored, so the next page view tries again
    }
    const data = response.ok ? ((await response.json()) as Record<string, string | undefined>) : {};
    const company: Company | null = data.ipDomain ? { name: data.ipOrganization ?? data.ipDomain, domain: data.ipDomain } : null;

    const seconds = company ? FOUND_SECONDS : NOT_FOUND_SECONDS;
    ctx.waitUntil(caches.default.put(cacheKey, Response.json(company, { headers: { "cache-control": `max-age=${seconds}` } })));
    return company;
  } catch (error) {
    console.error("Company lookup failed:", error);
    return null;
  }
}
