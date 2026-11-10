import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Creator OS",
  description:
    "The platform-agnostic operating system for UGC creators: every brand platform, one pipeline, one ledger.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <header className="site-header">
          <Link href="/" className="brand">
            Creator OS
          </Link>
          <nav>
            <Link href="/dashboard">Creator</Link>
            <Link href="/brand">Brand</Link>
            <Link href="/command-center">Command Center</Link>
          </nav>
        </header>
        <main>{children}</main>
      </body>
    </html>
  );
}
