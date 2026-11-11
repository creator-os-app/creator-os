"use server";

import { redirect } from "next/navigation";
import { z } from "zod";
import { safeNextPath } from "@creator-os/domain";
import type { ActionState } from "@/lib/action-state";
import { publicEnv } from "@/lib/env";
import { createClient } from "@/lib/supabase/server";

function callbackUrl(next: string): string {
  return `${publicEnv().siteUrl}/auth/callback?next=${encodeURIComponent(safeNextPath(next))}`;
}

export async function sendMagicLink(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const email = z.email().safeParse(
    String(formData.get("email") ?? "")
      .trim()
      .toLowerCase(),
  );
  if (!email.success) return { error: "Enter a valid email address." };

  const supabase = await createClient();
  const { error } = await supabase.auth.signInWithOtp({
    email: email.data,
    options: { emailRedirectTo: callbackUrl(String(formData.get("next") ?? "")) },
  });
  if (error) {
    console.error("signInWithOtp failed", error.status, error.code);
    return {
      error:
        error.status === 429
          ? "Too many attempts. Wait a minute and try again."
          : "We couldn't send the sign-in link. Please try again.",
    };
  }
  return { ok: true, message: `Check ${email.data} for a sign-in link.` };
}

export async function signInWithGoogle(formData: FormData): Promise<void> {
  const supabase = await createClient();
  const { data, error } = await supabase.auth.signInWithOAuth({
    provider: "google",
    options: { redirectTo: callbackUrl(String(formData.get("next") ?? "")) },
  });
  if (error || !data.url) {
    redirect("/login?error=google");
  }
  redirect(data.url);
}
