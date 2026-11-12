import { NextResponse, type NextRequest } from "next/server";
import { safeNextPath } from "@creator-os/domain";
import { publicEnv } from "@/lib/env";
import { createClient } from "@/lib/supabase/server";

/** Completes magic-link and OAuth sign-in (PKCE code exchange). */
export async function GET(request: NextRequest) {
  const { searchParams } = request.nextUrl;
  const code = searchParams.get("code");
  const next = safeNextPath(searchParams.get("next"));
  const site = publicEnv().siteUrl;

  if (code) {
    const supabase = await createClient();
    const { error } = await supabase.auth.exchangeCodeForSession(code);
    if (!error) return NextResponse.redirect(`${site}${next}`);
    console.error("exchangeCodeForSession failed", error.status, error.code);
  }
  return NextResponse.redirect(`${site}/login?error=callback`);
}
