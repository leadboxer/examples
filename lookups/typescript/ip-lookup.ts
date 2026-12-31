// Which company is behind an IP address? 20 credits, free when no company is found.
// Usage: node ip-lookup.ts 193.8.9.0

const ip = process.argv[2] ?? "193.8.9.0";

const url = new URL("https://api.leadboxer.com/v1/ip-lookup");
url.searchParams.set("ip", ip);

const response = await fetch(url, {
  headers: { "x-api-key": process.env.LEADBOXER_API_KEY! },
  signal: AbortSignal.timeout(30_000),
});
if (response.status === 404) {
  console.error("No company found, or only an internet provider. Nothing was charged.");
  process.exit(1);
}
if (!response.ok) throw new Error(`LeadBoxer answered ${response.status}: ${await response.text()}`);

const result = (await response.json()) as Record<string, string | undefined>;
if (!result.ipDomain) {
  console.error("No company found, or only an internet provider. Nothing was charged.");
  process.exit(1);
}
console.log(result.ipOrganization);
console.log(result.ipDomain);
console.log(result.ipUsageType);

export {};
