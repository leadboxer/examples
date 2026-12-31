// Who is behind a work email? 50 credits, free when no one is found.
// Usage: node email-lookup.ts jane@example.com

const email = process.argv[2];

const response = await fetch("https://api.leadboxer.com/v1/email-lookup", {
  method: "POST",
  headers: {
    "x-api-key": process.env.LEADBOXER_API_KEY!,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({ email }),
  signal: AbortSignal.timeout(30_000),
});
if (response.status === 404) {
  console.error("No profile found. Nothing was charged.");
  process.exit(1);
}
if (!response.ok) throw new Error(`LeadBoxer answered ${response.status}: ${await response.text()}`);

const result = (await response.json()) as Record<string, string | undefined>;
console.log(result.fullName);
console.log(result.headline);
console.log(result.location);

export {};
