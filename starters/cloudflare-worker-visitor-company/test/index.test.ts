import assert from "node:assert/strict";
import { beforeEach, test } from "node:test";
import worker from "../src/index.ts";

let lookups: number;
let toSite: Request | undefined;
let api: () => Response;
const store = new Map<string, Response>();
const waiting: Promise<unknown>[] = [];
const ctx = { waitUntil: (p: Promise<unknown>) => waiting.push(p) } as unknown as ExecutionContext;
const env = { LEADBOXER_API_KEY: "test-key" };

Object.assign(globalThis, {
  caches: { default: { match: async (k: string) => store.get(k)?.clone(), put: async (k: string, r: Response) => void store.set(k, r) } },
  fetch: async (input: string | Request) => {
    if (typeof input === "string") {
      lookups++;
      return api();
    }
    toSite = input;
    return new Response("page");
  },
});

const visit = async (headers: Record<string, string> = {}, path = "/") => {
  const response = await worker.fetch(
    new Request(`https://www.example.com${path}`, { headers: { "cf-connecting-ip": "193.8.9.0", "sec-fetch-dest": "document", ...headers } }), env, ctx);
  await Promise.all(waiting);
  return response;
};

beforeEach(() => {
  lookups = 0;
  toSite = undefined;
  store.clear();
  api = () => Response.json({ ipOrganization: "Café Example", ipDomain: "example.com" });
});

test("passes the company to the site and stores the answer", async () => {
  await visit();
  await visit();
  assert.equal(decodeURIComponent(toSite!.headers.get("x-visitor-company")!), "Café Example");
  assert.equal(toSite!.headers.get("x-visitor-company-domain"), "example.com");
  assert.equal(lookups, 1);
});

test("stores that no company was found, for a shorter time", async () => {
  api = () => Response.json({ ipIsp: "Some Provider" });
  await visit();
  await visit();
  assert.equal(toSite!.headers.get("x-visitor-company"), null);
  assert.equal(lookups, 1);
  assert.equal([...store.values()][0].headers.get("cache-control"), "max-age=86400");
});

test("an error never breaks the page and is not stored", async () => {
  api = () => new Response("", { status: 500 });
  assert.equal(await (await visit()).text(), "page");
  api = () => { throw new Error("timeout"); };
  assert.equal(await (await visit()).text(), "page");
  assert.equal(lookups, 2);
  assert.equal(store.size, 0);
});

test("a visitor can't set the headers, and images are not looked up", async () => {
  await visit({ "x-visitor-company": "Fake", "sec-fetch-dest": "image" });
  assert.equal(toSite!.headers.get("x-visitor-company"), null);
  assert.equal(lookups, 0);
});

test("shows the visitor's own company as JSON", async () => {
  const response = await visit({}, "/visitor-company");
  assert.equal(((await response.json()) as { company: { domain: string } }).company.domain, "example.com");
});
