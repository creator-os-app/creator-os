import { notFound } from "next/navigation";
import { requireSession } from "@/lib/session";

/** Platform staff only. Data access is enforced by RLS (private.is_staff()). */
export default async function CommandCenterPage() {
  const { supabase, staffRole } = await requireSession("/app/command-center");
  if (!staffRole) notFound();

  const [orgs, users, audit] = await Promise.all([
    supabase.from("organizations").select("kind"),
    supabase.from("profiles").select("id", { count: "exact", head: true }),
    supabase
      .from("audit_log")
      .select("id, occurred_at, actor_kind, actor_user_id, action, entity_type, entity_id")
      .order("occurred_at", { ascending: false })
      .limit(50),
  ]);
  for (const r of [orgs, users, audit]) if (r.error) throw r.error;

  const byKind = new Map<string, number>();
  for (const o of orgs.data ?? []) byKind.set(o.kind, (byKind.get(o.kind) ?? 0) + 1);

  return (
    <>
      <h1>
        Command Center <span className="label">{staffRole}</span>
      </h1>
      <div className="grid">
        <section className="card">
          <h2>Accounts</h2>
          <p className="stat">{users.count ?? 0}</p>
        </section>
        {["creator", "brand", "agency"].map((k) => (
          <section className="card" key={k}>
            <h2>{k[0]?.toUpperCase() + k.slice(1)} workspaces</h2>
            <p className="stat">{byKind.get(k) ?? 0}</p>
          </section>
        ))}
      </div>
      <section className="card">
        <h2>Recent activity (audit log)</h2>
        <table>
          <thead>
            <tr>
              <th>When (UTC)</th>
              <th>Actor</th>
              <th>Action</th>
              <th>Entity</th>
            </tr>
          </thead>
          <tbody>
            {audit.data?.map((a) => (
              <tr key={a.id}>
                <td>{new Date(a.occurred_at).toISOString().replace("T", " ").slice(0, 19)}</td>
                <td>
                  {a.actor_kind}
                  {a.actor_user_id ? ` · ${a.actor_user_id.slice(0, 8)}` : ""}
                </td>
                <td>{a.action}</td>
                <td className="muted">{a.entity_id?.slice(0, 8) ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
