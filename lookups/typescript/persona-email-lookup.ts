// The work email of one person. 25 credits, free when no email is found.
// Usage: node persona-email-lookup.ts https://www.linkedin.com/in/janedoe

const linkedinUrl = process.argv[2];

const response = await fetch("https://api.leadboxer.com/v1/persona-email-lookup", {
  method: "POST",
  headers: {
    "x-api-key": process.env.LEADBOXER_API_KEY!,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({ linkedinUrl }),
  signal: AbortSignal.timeout(30_000),
});
if (response.status === 404) {
  console.error("No email found. Nothing was charged.");
  process.exit(1);
}
if (!response.ok) throw new Error(`LeadBoxer answered ${response.status}: ${await response.text()}`);

const result = (await response.json()) as Record<string, string | undefined>;
console.log(result.email);

export {};
