export default function BrandPage() {
  return (
    <>
      <h1>
        Brand <span className="label">Placeholder</span>
      </h1>
      <p className="muted">
        The brand platform is Milestone 3 (T-015/T-016): campaign creation,
        brief upload, creator recruitment, submission review with timestamped
        notes, approvals that write earnings, and spend reporting. The role
        and RLS groundwork it needs is already in schema v1: a brand account
        sees only its own campaigns and the applications and submissions
        addressed to it.
      </p>
      <section className="card">
        <h2>Your campaigns</h2>
        <p className="muted">No campaigns yet — this route is a placeholder.</p>
      </section>
    </>
  );
}
