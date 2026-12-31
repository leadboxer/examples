import assert from "node:assert/strict";
import { afterEach, test } from "node:test";
import { companyDomain, findCompany } from "./lib/leadboxer.ts";

const realFetch = globalThis.fetch;
afterEach(() => {
  globalThis.fetch = realFetch;
});
const answer = (status: number, body: unknown) => {
  globalThis.fetch = async () => Response.json(body, { status });
};

test("takes the company domain from a work email", () => {
  assert.equal(companyDomain(" Jane@Example.com "), "example.com");
  assert.equal(companyDomain("jane@gmail.com"), null);
  assert.equal(companyDomain("not-an-email"), null);
});

test("returns the company", async () => {
  answer(200, { organizationName: "Example", organizationIndustryName: "Software", organizationAddress: { organizationCountry: "Netherlands" } });
  assert.deepEqual(await findCompany("example.com"), {
    name: "Example", domain: "example.com", industry: "Software", employees: undefined, country: "Netherlands",
  });
});

test("an unknown company is null, any other error is thrown", async () => {
  answer(404, {});
  assert.equal(await findCompany("unknown.example"), null);
  answer(401, {});
  await assert.rejects(findCompany("example.com"), /401/);
});
