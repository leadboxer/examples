// Company details for a domain. 10 credits, free when the domain is not found.
// Usage: node domain-lookup.ts leadboxer.com

const domain = process.argv[2] ?? "leadboxer.com";

const url = new URL("https://api.leadboxer.com/v1/domain-lookup");
url.searchParams.set("domain", domain);

const response = await fetch(url, {
  headers: { "x-api-key": process.env.LEADBOXER_API_KEY! },
  signal: AbortSignal.timeout(30_000),
});
if (response.status === 404) {
  console.error("Domain not found. Nothing was charged.");
  process.exit(1);
}
if (!response.ok) throw new Error(`LeadBoxer answered ${response.status}: ${await response.text()}`);

const result = (await response.json()) as Record<string, string | undefined>;
console.log(result.organizationName);
console.log(result.organizationIndustryName);
console.log(result.organizationEmployeeCountRangeName);

export {};
