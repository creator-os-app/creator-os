import { NextResponse } from "next/server";
import { publicEnv } from "@/lib/env";
import { createClient } from "@/lib/supabase/server";

// POST only, so a cross-site link or image cannot sign the user out.
export async function POST() {
  const supabase = await createClient();
  await supabase.auth.signOut();
  return NextResponse.redirect(`${publicEnv().siteUrl}/login`, { status: 303 });
}
