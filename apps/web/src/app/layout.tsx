import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Creator OS",
  description: "The operating system for UGC creators and the brands that hire them.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
