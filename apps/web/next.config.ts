import type { NextConfig } from "next";

// Hosting is not decided yet (Cloudflare Workers via OpenNext vs Vercel Pro;
// see docs/TECHNICAL_ASSESSMENT.md §3.2). Nothing is deployed.
const securityHeaders = [
  { key: "X-Frame-Options", value: "DENY" },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
  { key: "Strict-Transport-Security", value: "max-age=63072000; includeSubDomains" },
];

const nextConfig: NextConfig = {
  poweredByHeader: false,
  transpilePackages: ["@creator-os/db", "@creator-os/domain"],
  async headers() {
    return [{ source: "/:path*", headers: securityHeaders }];
  },
};

export default nextConfig;
