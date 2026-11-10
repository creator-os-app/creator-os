export default function HomePage() {
  return (
    <>
      <h1>
        Creator OS <span className="label">Skeleton — T-002</span>
      </h1>
      <p>
        One pipeline and one ledger for a creator&apos;s work across every
        platform — TRYBE, Aspire, Join Brands, Insense, Collabstr, direct
        brand deals, and whatever comes next. The core is platform-neutral
        (decision D-017); platforms plug in as connectors.
      </p>
      <div className="grid">
        <section className="card">
          <h2>Creator</h2>
          <p className="muted">
            Today view: filming assignments, deadlines, and money by stage —
            potential, earned, receivable, received, disputed. Never blended.
          </p>
          <p>
            <a href="/dashboard">Open the creator dashboard placeholder</a>
          </p>
        </section>
        <section className="card">
          <h2>Brand</h2>
          <p className="muted">
            Campaigns, briefs, applications, reviews and spend — scoped to the
            brand&apos;s own campaigns only.
          </p>
          <p>
            <a href="/brand">Open the brand view placeholder</a>
          </p>
        </section>
        <section className="card">
          <h2>Command Center</h2>
          <p className="muted">
            Founders only: creators, brands, agent activity, automations and
            the audit log.
          </p>
          <p>
            <a href="/command-center">Open the Command Center placeholder</a>
          </p>
        </section>
      </div>
      <p className="muted">
        Status: this is the T-002 repo skeleton. Pages are placeholders;
        database schema and the connector interface are written but not yet
        run against a live database. See the repo README for honesty labels.
      </p>
    </>
  );
}
