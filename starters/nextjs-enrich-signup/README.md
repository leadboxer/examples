# Next.js: add company details to a new sign-up

Someone signs up with a work email. The server looks up the company behind the domain, so you know the name, industry, size and country without a longer form.

```bash
npm install
cp .env.example .env.local   # fill in your key: https://signup.leadboxer.com/?from=examples-nextjs
npm run dev                  # http://localhost:3000
```

- [`lib/leadboxer.ts`](lib/leadboxer.ts) calls the API. 10 credits per company found.
- [`app/api/signup/route.ts`](app/api/signup/route.ts) handles the form. Save the user in your database there.
- Personal addresses such as Gmail are skipped. A failed lookup never stops a sign-up.

Before you go live, put a limit on the form, for example with a captcha. Otherwise a bot can use up your credits.
