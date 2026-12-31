import type { ReactNode } from "react";

export const metadata = { title: "Sign-up with company details" };

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "system-ui", maxWidth: 480, margin: "80px auto", padding: "0 16px" }}>{children}</body>
    </html>
  );
}
