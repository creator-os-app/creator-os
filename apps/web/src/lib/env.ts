import { z } from "zod";

const PublicEnv = z.object({
  supabaseUrl: z.url(),
  supabaseKey: z.string().min(20, "looks too short to be a Supabase key"),
  siteUrl: z.url(),
});
export type PublicEnv = z.infer<typeof PublicEnv>;

let cached: PublicEnv | undefined;

/**
 * Validated public configuration. Throws a plain-language error naming the
 * missing variable instead of failing obscurely deep inside a request.
 * (process.env.NEXT_PUBLIC_* must be referenced literally so Next can inline them.)
 */
export function publicEnv(): PublicEnv {
  if (cached) return cached;
  const parsed = PublicEnv.safeParse({
    supabaseUrl: process.env.NEXT_PUBLIC_SUPABASE_URL,
    supabaseKey: process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY,
    siteUrl: process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000",
  });
  if (!parsed.success) {
    throw new Error(
      "Creator OS is not configured. Copy apps/web/.env.example to apps/web/.env.local and fill it in.\n" +
        z.prettifyError(parsed.error),
    );
  }
  cached = { ...parsed.data, siteUrl: parsed.data.siteUrl.replace(/\/$/, "") };
  return cached;
}
