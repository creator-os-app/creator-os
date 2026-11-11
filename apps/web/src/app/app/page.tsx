import Link from "next/link";
import {
  EARNING_STATES,
  EARNING_STATE_LABELS,
  OPPORTUNITY_STAGES,
  OPPORTUNITY_STAGE_LABELS,
  formatMoney,
  totalsByState,
} from "@creator-os/domain";
import { requireSession } from "@/lib/session";

export default async function OverviewPage() {
  const { supabase, current, profile } = await requireSession();
  const org = current.org;

  if (org.kind !== "creator") {
    return (
      <>
        <h1>{org.name}</h1>
        <p className="muted">
          {org.kind === "brand" ? "Brand" : "Agency"} workspace · your role: {current.role}
        </p>
        <section className="card">
          <h2>Coming next</h2>
          <p className="muted">
            Campaigns, briefs, applications and reviews arrive in Milestone 6. For now you can
            complete the <Link href="/app/profile">profile</Link> and{" "}
            <Link href="/app/members">invite your team</Link>.
          </p>
        </section>
      </>
    );
  }

  const [creatorProfile, opportunities, earnings] = await Promise.all([
    supabase
      .from("creator_profiles")
      .select("headline, niches, country")
      .eq("org_id", org.id)
      .maybeSingle(),
    supabase.from("opportunities").select("stage").eq("org_id", org.id).is("deleted_at", null),
    supabase
      .from("external_earnings")
      .select("state, currency, amount_cents")
      .eq("org_id", org.id)
      .is("deleted_at", null),
  ]);
  for (const r of [creatorProfile, opportunities, earnings]) if (r.error) throw r.error;

  const p = creatorProfile.data;
  const profileComplete = Boolean(p?.headline && p.niches.length && p.country);
  const stageCounts = new Map<string, number>();
  for (const o of opportunities.data ?? []) {
    stageCounts.set(o.stage, (stageCounts.get(o.stage) ?? 0) + 1);
  }
  const totals = totalsByState(earnings.data ?? []);

  return (
    <>
      <h1>Welcome{profile?.display_name ? `, ${profile.display_name}` : ""}</h1>
      <p className="muted">
        {org.is_personal ? "Your personal creator workspace" : `${org.name} · creator workspace`}
      </p>

      {!profileComplete ? (
        <section className="card callout">
          <h2>Finish your creator profile</h2>
          <p className="muted">Add a headline, your niches and your country.</p>
          <Link href="/app/profile" className="button">
            Complete profile
          </Link>
        </section>
      ) : null}

      <div className="grid">
        <section className="card">
          <h2>Pipeline</h2>
          {opportunities.data?.length ? (
            <ul className="plain">
              {OPPORTUNITY_STAGES.filter((s) => stageCounts.has(s)).map((s) => (
                <li key={s}>
                  {OPPORTUNITY_STAGE_LABELS[s]}: {stageCounts.get(s)}
                </li>
              ))}
            </ul>
          ) : (
            <p className="muted">No deals yet. The pipeline board arrives in Milestone 2.</p>
          )}
        </section>
        <section className="card">
          <h2>Money by stage</h2>
          <p className="muted small">Each stage is shown separately — never added together.</p>
          <ul className="plain">
            {EARNING_STATES.map((state) => {
              const byCurrency = Object.entries(totals[state]);
              return (
                <li key={state}>
                  {EARNING_STATE_LABELS[state]}:{" "}
                  {byCurrency.length
                    ? byCurrency.map(([cur, amt]) => formatMoney(amt, cur)).join(" · ")
                    : formatMoney(0, "USD")}
                </li>
              );
            })}
          </ul>
        </section>
      </div>
    </>
  );
}
