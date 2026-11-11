import { redirect } from "next/navigation";
import { roleAtLeast } from "@creator-os/domain";
import { ActionForm } from "@/components/action-form";
import { requireSession } from "@/lib/session";
import { inviteMember, removeMember, revokeInvitation, setMemberRole } from "../actions";

export default async function MembersPage() {
  const { supabase, current, user } = await requireSession("/app/members");
  if (current.org.is_personal) redirect("/app");
  const isAdmin = roleAtLeast(current.role, "admin");
  const isOwner = current.role === "owner";

  const members = await supabase
    .from("org_members")
    .select("user_id, role, created_at")
    .eq("org_id", current.org.id)
    .order("created_at");
  if (members.error) throw members.error;

  const ids = members.data.map((m) => m.user_id);
  const [profiles, invitations] = await Promise.all([
    supabase.from("profiles").select("id, display_name").in("id", ids),
    isAdmin
      ? supabase
          .from("org_invitations")
          .select("id, email, role, expires_at")
          .eq("org_id", current.org.id)
          .is("accepted_at", null)
          .is("revoked_at", null)
          .gt("expires_at", new Date().toISOString())
          .order("created_at", { ascending: false })
      : null,
  ]);
  const names = new Map((profiles.data ?? []).map((p) => [p.id, p.display_name]));

  return (
    <>
      <h1>Members · {current.org.name}</h1>

      <section className="card">
        <table>
          <thead>
            <tr>
              <th>Member</th>
              <th>Role</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {members.data.map((m) => {
              const self = m.user_id === user.id;
              const canManage = isAdmin && (isOwner || m.role !== "owner");
              return (
                <tr key={m.user_id}>
                  <td>
                    {names.get(m.user_id) ?? "Member"}{" "}
                    {self ? <span className="muted">(you)</span> : null}
                  </td>
                  <td>
                    {canManage ? (
                      <ActionForm action={setMemberRole} submitLabel="Change" inline>
                        <input type="hidden" name="userId" value={m.user_id} />
                        <select name="role" defaultValue={m.role} aria-label="Role">
                          <option value="viewer">Viewer</option>
                          <option value="member">Member</option>
                          <option value="admin">Admin</option>
                          {isOwner ? <option value="owner">Owner</option> : null}
                        </select>
                      </ActionForm>
                    ) : (
                      m.role
                    )}
                  </td>
                  <td>
                    {canManage || self ? (
                      <ActionForm
                        action={removeMember}
                        submitLabel={self ? "Leave" : "Remove"}
                        pendingLabel="…"
                        inline
                      >
                        <input type="hidden" name="userId" value={m.user_id} />
                      </ActionForm>
                    ) : null}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </section>

      {isAdmin ? (
        <section className="card">
          <h2>Invite someone</h2>
          <ActionForm
            action={inviteMember}
            submitLabel="Create invitation link"
            pendingLabel="Creating…"
          >
            <label>
              Email
              <input type="email" name="email" required />
            </label>
            <label>
              Role
              <select name="role" defaultValue="member">
                <option value="viewer">Viewer — read only</option>
                <option value="member">Member — can edit</option>
                <option value="admin">Admin — can manage members</option>
              </select>
            </label>
          </ActionForm>

          {invitations?.data?.length ? (
            <>
              <h3>Pending invitations</h3>
              <ul className="plain">
                {invitations.data.map((inv) => (
                  <li key={inv.id} className="row">
                    <span>
                      {inv.email} · {inv.role} · expires{" "}
                      {new Date(inv.expires_at).toLocaleDateString("en-US")}
                    </span>
                    <ActionForm
                      action={revokeInvitation}
                      submitLabel="Revoke"
                      pendingLabel="…"
                      inline
                    >
                      <input type="hidden" name="invitationId" value={inv.id} />
                    </ActionForm>
                  </li>
                ))}
              </ul>
            </>
          ) : null}
        </section>
      ) : null}
    </>
  );
}
