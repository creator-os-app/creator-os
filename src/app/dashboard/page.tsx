const MONEY_STATES = [
  "potential",
  "earned",
  "receivable",
  "received",
  "disputed",
] as const;

export default function CreatorDashboardPage() {
  return (
    <>
      <h1>
        Creator — Today <span className="label">Placeholder</span>
      </h1>
      <p className="muted">
        T-003 builds the real slice: real assignments imported from the
        creator&apos;s pipeline, brief view, AI hooks/scripts for approval,
        and the 7 AM brief. Nothing below is live data.
      </p>

      <section className="card">
        <h2>Filming assignments</h2>
        <p className="muted">
          No assignments yet. Assignments arrive from campaigns and deals —
          platform-synced or manual — once connectors run (T-003/T-020).
        </p>
      </section>

      <section className="card">
        <h2>Money by stage</h2>
        <p className="muted">
          Ledger states are kept separate by schema design and are never
          summed into one blended total.
        </p>
        <ul>
          {MONEY_STATES.map((state) => (
            <li key={state}>
              {state}: <span className="muted">$0.00 (placeholder)</span>
            </li>
          ))}
        </ul>
      </section>

      <section className="card">
        <h2>Connected platforms</h2>
        <p className="muted">
          Platform connections (public.platform_connections) will list here:
          TRYBE first, then the connector registry expansion in T-020.
        </p>
      </section>
    </>
  );
}
