/** Mirrors public.org_role, ordered low → high exactly like the database enum. */
export const ORG_ROLES = ["viewer", "member", "admin", "owner"] as const;
export type OrgRole = (typeof ORG_ROLES)[number];

export const ORG_KINDS = ["creator", "brand", "agency", "internal"] as const;
export type OrgKind = (typeof ORG_KINDS)[number];

/** UI hint only — the database enforces the real rule. */
export function roleAtLeast(role: OrgRole, min: OrgRole): boolean {
  return ORG_ROLES.indexOf(role) >= ORG_ROLES.indexOf(min);
}

/** Only allow same-origin relative paths as post-login redirects. */
export function safeNextPath(next: string | null | undefined, fallback = "/app"): string {
  if (!next || !next.startsWith("/") || next.startsWith("//") || next.startsWith("/\\")) {
    return fallback;
  }
  return next;
}
