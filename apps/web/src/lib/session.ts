import "server-only";
import { cache } from "react";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import type { Enums } from "@creator-os/db";
import { createClient } from "@/lib/supabase/server";

/** Which workspace the user is looking at. A UI preference, not a security boundary. */
export const CURRENT_ORG_COOKIE = "cos_org";

export interface Membership {
  role: Enums<"org_role">;
  org: {
    id: string;
    name: string;
    kind: Enums<"org_kind">;
    is_personal: boolean;
    slug: string;
  };
}

/** Loads the signed-in user's context once per request. Null when signed out. */
export const getSession = cache(async () => {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) return null;

  const [members, staff, profile] = await Promise.all([
    supabase
      .from("org_members")
      .select("role, organizations!inner(id, name, kind, is_personal, slug)")
      .eq("user_id", user.id),
    supabase
      .from("staff_members")
      .select("role")
      .eq("user_id", user.id)
      .is("revoked_at", null)
      .maybeSingle(),
    supabase.from("profiles").select("display_name, timezone").eq("id", user.id).maybeSingle(),
  ]);
  if (members.error) throw members.error;

  const memberships: Membership[] = (members.data ?? [])
    .map((row) => ({ role: row.role, org: row.organizations }))
    .sort((a, b) =>
      a.org.is_personal === b.org.is_personal
        ? a.org.name.localeCompare(b.org.name)
        : a.org.is_personal
          ? -1
          : 1,
    );

  const preferred = (await cookies()).get(CURRENT_ORG_COOKIE)?.value;
  const current =
    memberships.find((m) => m.org.id === preferred) ??
    memberships.find((m) => m.org.is_personal) ??
    memberships[0];
  if (!current) {
    // Signup provisioning guarantees a personal workspace; reaching this
    // means the database trigger did not run.
    throw new Error("Your account has no workspace. Please contact support.");
  }

  return {
    supabase,
    user,
    profile: profile.data,
    memberships,
    current,
    staffRole: staff.data?.role ?? null,
  };
});

export type Session = NonNullable<Awaited<ReturnType<typeof getSession>>>;

export async function requireSession(next = "/app"): Promise<Session> {
  const session = await getSession();
  if (!session) redirect(`/login?next=${encodeURIComponent(next)}`);
  return session;
}
