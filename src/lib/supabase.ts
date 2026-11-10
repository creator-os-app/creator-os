import { createClient, type SupabaseClient } from "@supabase/supabase-js";

/**
 * Browser Supabase client (anon key; row-level security is the guard).
 *
 * No Supabase project exists yet — creating the free-tier project is part of
 * T-002 acceptance and needs founder sign-off on the account it lives under
 * (SECURITY_AND_OWNERSHIP.md gap list). Until env vars are set this throws a
 * plain-language error instead of failing obscurely.
 */
let browserClient: SupabaseClient | null = null;

export function getSupabaseBrowserClient(): SupabaseClient {
  if (browserClient) return browserClient;

  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const anonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
  if (!url || !anonKey) {
    throw new Error(
      "Supabase is not configured yet. Copy .env.example to .env.local and fill in the project URL and anon key.",
    );
  }

  browserClient = createClient(url, anonKey);
  return browserClient;
}
