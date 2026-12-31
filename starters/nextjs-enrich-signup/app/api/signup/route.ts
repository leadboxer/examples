import { companyDomain, findCompany, type Company } from "../../../lib/leadboxer";

export async function POST(request: Request) {
  const { email } = await request.json().catch(() => ({ email: null }));
  if (typeof email !== "string" || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
    return Response.json({ error: "Enter a valid email address." }, { status: 400 });
  }

  // A failed lookup must never stop a sign-up.
  let company: Company | null = null;
  const domain = companyDomain(email);
  if (domain) {
    try {
      company = await findCompany(domain);
    } catch (error) {
      console.error("Company lookup failed:", error);
    }
  }

  // TODO: save the user and the company in your database. Delete or refresh the company data after 30 days.

  return Response.json({ email, company });
}
