// Runs on the server only: the API key must never reach the browser.

export interface Company {
  name: string;
  domain: string;
  industry?: string;
  employees?: string;
  country?: string;
}

// Addresses at these providers say nothing about the company someone works for.
const PERSONAL = new Set([
  "gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "live.com", "yahoo.com",
  "icloud.com", "me.com", "aol.com", "proton.me", "protonmail.com", "gmx.com", "gmx.net", "mail.com",
]);

export function companyDomain(email: string): string | null {
  const domain = email.trim().toLowerCase().split("@")[1];
  return domain && domain.includes(".") && !PERSONAL.has(domain) ? domain : null;
}

/** Costs 10 credits. Returns null when the company is unknown, which is free. */
export async function findCompany(domain: string): Promise<Company | null> {
  const url = new URL("https://api.leadboxer.com/v1/domain-lookup");
  url.searchParams.set("domain", domain);
  const response = await fetch(url, {
    headers: { "x-api-key": process.env.LEADBOXER_API_KEY ?? "" },
    signal: AbortSignal.timeout(5_000),
  });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`LeadBoxer answered ${response.status}`);
  const data = await response.json();
  return {
    name: data.organizationName,
    domain,
    industry: data.organizationIndustryName,
    employees: data.organizationEmployeeCountRangeName,
    country: data.organizationAddress?.organizationCountry,
  };
}
