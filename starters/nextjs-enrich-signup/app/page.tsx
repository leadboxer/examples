"use client";

import { useState, type FormEvent } from "react";
import type { Company } from "../lib/leadboxer";

export default function Page() {
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const email = new FormData(event.currentTarget).get("email");
    setBusy(true);
    try {
      const response = await fetch("/api/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email }),
      });
      const result: { error?: string; company?: Company | null } = await response.json();
      const c = result.company;
      setMessage(
        result.error ??
          (c ? `Welcome! You work at ${[c.name, c.industry, c.employees && `${c.employees} people`].filter(Boolean).join(", ")}.` : "Welcome!"),
      );
    } catch {
      setMessage("Something went wrong. Try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <h1>Sign up</h1>
      <form onSubmit={submit}>
        <label htmlFor="email">Work email</label>
        <br />
        <input id="email" name="email" type="email" required style={{ padding: 8, width: 280 }} />{" "}
        <button disabled={busy} style={{ padding: 8 }}>
          Sign up
        </button>
      </form>
      <p role="status">{message}</p>
    </main>
  );
}
