export default function CommandCenterPage() {
  return (
    <>
      <h1>
        Command Center <span className="label">Placeholder</span>
      </h1>
      <p className="muted">
        Founders only (Milestone 4, T-017). The audit log and role system it
        reads from are designed from M1 so they never have to be retrofitted:
        public.audit_log is append-only, and every agent action starts as a
        row in public.agent_jobs with its approval state.
      </p>
      <section className="card">
        <h2>Audit log</h2>
        <p className="muted">
          Read access is restricted by RLS to founder/admin roles. The viewer
          ships with T-017; the log itself is schema v1, live from the first
          migration.
        </p>
      </section>
      <section className="card">
        <h2>Agent activity</h2>
        <p className="muted">
          Agent jobs (T-009) will surface here with approval gates: an agent
          drafts, a human approves, nothing external sends silently.
        </p>
      </section>
    </>
  );
}
