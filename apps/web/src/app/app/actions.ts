"use server";

import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { z } from "zod";
import { describeDbError, type ActionState } from "@/lib/action-state";
import { publicEnv } from "@/lib/env";
import { CURRENT_ORG_COOKIE, requireSession } from "@/lib/session";

// Every action below runs as the signed-in user. The database (RLS, column
// grants, RPC checks) is the authority; validation here is for good error
// messages, not security.

async function rememberOrg(orgId: string) {
  (await cookies()).set(CURRENT_ORG_COOKIE, orgId, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production",
    path: "/",
    maxAge: 60 * 60 * 24 * 365,
  });
}

const list = (max: number) =>
  z
    .string()
    .transform((s) =>
      s
        .split(",")
        .map((v) => v.trim())
        .filter(Boolean),
    )
    .pipe(z.array(z.string().max(40)).max(max));

const optionalText = (max: number) =>
  z
    .string()
    .trim()
    .max(max)
    .transform((s) => (s === "" ? null : s));

function fields(formData: FormData, names: string[]) {
  return Object.fromEntries(names.map((n) => [n, String(formData.get(n) ?? "")]));
}

// Workspaces ------------------------------------------------------------------

export async function switchOrg(formData: FormData): Promise<void> {
  const session = await requireSession();
  const orgId = String(formData.get("orgId") ?? "");
  if (session.memberships.some((m) => m.org.id === orgId)) {
    await rememberOrg(orgId);
  }
  redirect("/app");
}

const CreateOrg = z.object({
  kind: z.enum(["creator", "brand", "agency"]),
  name: z.string().trim().min(1, "Name is required.").max(120),
});

export async function createOrganization(
  _prev: ActionState,
  formData: FormData,
): Promise<ActionState> {
  const { supabase } = await requireSession();
  const input = CreateOrg.safeParse(fields(formData, ["kind", "name"]));
  if (!input.success) return { error: input.error.issues[0]?.message ?? "Invalid input." };

  const { data, error } = await supabase.rpc("create_organization", {
    p_kind: input.data.kind,
    p_name: input.data.name,
  });
  if (error || !data) return { error: describeDbError(error) };

  await rememberOrg(data);
  redirect("/app");
}

// Profiles ------------------------------------------------------------------------

const Account = z.object({
  display_name: z.string().trim().min(1, "Display name is required.").max(80),
  timezone: z
    .string()
    .trim()
    .refine((tz) => Intl.supportedValuesOf("timeZone").includes(tz) || tz === "UTC", {
      message: "Choose a valid time zone.",
    }),
});

export async function updateAccount(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const { supabase, user } = await requireSession();
  const input = Account.safeParse(fields(formData, ["display_name", "timezone"]));
  if (!input.success) return { error: input.error.issues[0]?.message ?? "Invalid input." };

  const { error } = await supabase.from("profiles").update(input.data).eq("id", user.id);
  if (error) return { error: describeDbError(error) };
  revalidatePath("/app", "layout");
  return { ok: true, message: "Saved." };
}

const CreatorProfile = z.object({
  headline: optionalText(140),
  bio: optionalText(2000),
  niches: list(20),
  languages: list(10),
  country: z
    .string()
    .trim()
    .toUpperCase()
    .refine((c) => c === "" || /^[A-Z]{2}$/.test(c), "Use a two-letter country code, e.g. US.")
    .transform((c) => (c === "" ? null : c)),
});

export async function updateCreatorProfile(
  _prev: ActionState,
  formData: FormData,
): Promise<ActionState> {
  const { supabase, current } = await requireSession();
  const input = CreatorProfile.safeParse(
    fields(formData, ["headline", "bio", "niches", "languages", "country"]),
  );
  if (!input.success) return { error: input.error.issues[0]?.message ?? "Invalid input." };

  const { data, error } = await supabase
    .from("creator_profiles")
    .update(input.data)
    .eq("org_id", current.org.id)
    .select("org_id");
  if (error) return { error: describeDbError(error) };
  if (!data?.length) return { error: "You don't have permission to edit this profile." };
  revalidatePath("/app", "layout");
  return { ok: true, message: "Profile saved." };
}

const BrandProfile = z.object({
  website: z
    .string()
    .trim()
    .refine((w) => w === "" || /^https?:\/\/\S+$/.test(w), "Website must start with https://")
    .transform((w) => (w === "" ? null : w)),
  industry: optionalText(80),
  description: optionalText(2000),
});

export async function updateBrandProfile(
  _prev: ActionState,
  formData: FormData,
): Promise<ActionState> {
  const { supabase, current } = await requireSession();
  const input = BrandProfile.safeParse(fields(formData, ["website", "industry", "description"]));
  if (!input.success) return { error: input.error.issues[0]?.message ?? "Invalid input." };

  const { data, error } = await supabase
    .from("brand_profiles")
    .update(input.data)
    .eq("org_id", current.org.id)
    .select("org_id");
  if (error) return { error: describeDbError(error) };
  if (!data?.length) return { error: "You don't have permission to edit this profile." };
  revalidatePath("/app", "layout");
  return { ok: true, message: "Profile saved." };
}

// Members & invitations ---------------------------------------------------------

const Invite = z.object({
  email: z.email("Enter a valid email address."),
  role: z.enum(["viewer", "member", "admin"]),
});

export async function inviteMember(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const { supabase, current } = await requireSession();
  const input = Invite.safeParse({
    email: String(formData.get("email") ?? "")
      .trim()
      .toLowerCase(),
    role: String(formData.get("role") ?? ""),
  });
  if (!input.success) return { error: input.error.issues[0]?.message ?? "Invalid input." };

  const { data: token, error } = await supabase.rpc("create_org_invitation", {
    p_org_id: current.org.id,
    p_email: input.data.email,
    p_role: input.data.role,
  });
  if (error || !token) return { error: describeDbError(error) };

  revalidatePath("/app/members");
  return {
    ok: true,
    message: `Invitation created for ${input.data.email}. Send them this link (shown once, valid 7 days). Email delivery arrives in a later milestone.`,
    reveal: `${publicEnv().siteUrl}/invite/${token}`,
  };
}

export async function revokeInvitation(
  _prev: ActionState,
  formData: FormData,
): Promise<ActionState> {
  const { supabase } = await requireSession();
  const { error } = await supabase.rpc("revoke_org_invitation", {
    p_invitation_id: String(formData.get("invitationId") ?? ""),
  });
  if (error) return { error: describeDbError(error) };
  revalidatePath("/app/members");
  return { ok: true };
}

const MemberRole = z.object({
  userId: z.uuid(),
  role: z.enum(["viewer", "member", "admin", "owner"]),
});

export async function setMemberRole(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const { supabase, current } = await requireSession();
  const input = MemberRole.safeParse(fields(formData, ["userId", "role"]));
  if (!input.success) return { error: "Invalid input." };

  const { error } = await supabase.rpc("set_org_member_role", {
    p_org_id: current.org.id,
    p_user_id: input.data.userId,
    p_role: input.data.role,
  });
  if (error) return { error: describeDbError(error) };
  revalidatePath("/app/members");
  return { ok: true, message: "Role updated." };
}

export async function removeMember(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const { supabase, current, user } = await requireSession();
  const userId = z.uuid().safeParse(String(formData.get("userId") ?? ""));
  if (!userId.success) return { error: "Invalid input." };

  const { error } = await supabase.rpc("remove_org_member", {
    p_org_id: current.org.id,
    p_user_id: userId.data,
  });
  if (error) return { error: describeDbError(error) };
  if (userId.data === user.id) {
    (await cookies()).delete(CURRENT_ORG_COOKIE);
    redirect("/app");
  }
  revalidatePath("/app/members");
  return { ok: true };
}

export async function acceptInvitation(
  _prev: ActionState,
  formData: FormData,
): Promise<ActionState> {
  const { supabase } = await requireSession();
  const token = String(formData.get("token") ?? "");
  if (!/^[0-9a-f]{64}$/.test(token)) return { error: "This invitation link is malformed." };

  const { data: orgId, error } = await supabase.rpc("accept_org_invitation", { p_token: token });
  if (error || !orgId) return { error: describeDbError(error) };

  await rememberOrg(orgId);
  redirect("/app");
}
