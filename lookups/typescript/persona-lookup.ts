// Who has this job title at a company? 10 credits, free when no one is found.
// Usage: node persona-lookup.ts example.com "Head of Marketing"

const [domain, jobTitle] = process.argv.slice(2);

const response = await fetch("https://api.leadboxer.com/v1/persona-lookup", {
  method: "POST",
  headers: {
    "x-api-key": process.env.LEADBOXER_API_KEY!,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({ domain, jobTitles: [jobTitle], limit: 5 }),
  signal: AbortSignal.timeout(30_000),
});
if (response.status === 404) {
  console.error("No one found. Nothing was charged.");
  process.exit(1);
}
if (!response.ok) throw new Error(`LeadBoxer answered ${response.status}: ${await response.text()}`);

interface Person {
  fullName: string;
  title: string;
  linkedinUrl: string;
}
const result = (await response.json()) as { people: Person[] };
for (const person of result.people) {
  console.log(person.fullName, "|", person.title, "|", person.linkedinUrl);
}

export {};
