# Build Plan — how many pieces, and in what order

Date: 2026-11-11 · Status: **proposed, not approved**

Written in plain language for both founders. A **piece** is one task small enough for a single pull request. Counts are estimates and Stage 1 is the only stage estimated with confidence; later stages get firmer as earlier ones land.

Based on reading the actual code and migrations on branch `claude/vigilant-mendel-39afsp`, not just the docs.

## What we are building (the simple version)

A web app that sits next to TRYBE. Creators keep using TRYBE for free to find and submit to campaigns. We charge for the work TRYBE leaves to them:

1. **AI editing** — cuts, captions, cleanup. Raw clip to submittable video.
2. **AI agent** — reads briefs, drafts applications and replies, tracks deadlines, sends a daily what-is-due check-in.

Packages: Self-serve (editing + agent), Assisted (plus our team reviewing videos and helping with pitches and rates), White glove (personal setup, agency deals, outreach and negotiation done for them). Referrals across all tiers.

Web app first, not an app store app. It opens in any browser on a phone or laptop, nothing to install, and creators can add it to their home screen. App store versions come later if we want them.

We do not scrape TRYBE and we never store a creator's TRYBE password. The agent prepares everything; the creator presses submit.

---

## Stage 0 — what already exists

Verified by reading the code. Nothing is deployed, so no creator can reach any of it yet.

| Built | Detail |
|---|---|
| Database foundation | 6 migrations, 17 tables, 7 protected functions. Covers people, organisations, memberships, invitations, staff, creator and brand profiles, platforms and connections, a deals pipeline, earnings tracking, notifications, feature flags, and an audit log that cannot be edited |
| Security | Row-level security on every table, plus a test suite (81 tests) that proves one creator cannot see another creator's data. This is the expensive part and it is done |
| Sign-in | Email magic link and Google |
| Pages | Landing stub, login, dashboard, profile, team members, create workspace, accept invite, Command Center (staff) |
| Shared code | Money rules, org rules, TypeScript types, connector interface with a TRYBE stub that does nothing yet |
| CI | GitHub Actions config written; has never run because no pull request has been opened |

**What that means in plain terms:** the foundation and the locks are built. There is no front door, no product, and no way to pay.

The existing landing page says *Early development*. The dashboard says the pipeline board arrives in Milestone 2 and campaigns in Milestone 6. Those are placeholders, not features.

---

## Stage 1 — the front door (~14 pieces)

**Goal:** a real web address where a creator can land, apply, and get accepted by us. The first thing we can show anyone.

| # | Piece | What it does |
|---|---|---|
| 1 | Finish Supabase setup | Confirm the one-time script has been run, wire up the keys, both founders sign in |
| 2 | First pull request to main | Makes CI run for the first time |
| 3 | Pick hosting and deploy | The app gets a live web address (Vercel or Cloudflare — still undecided) |
| 4 | Domain | Point a real domain at it |
| 5 | Landing page | Replace the stub with real copy: what we do, what it costs, apply button |
| 6 | Applications table | Where applications are stored, with security rules and tests |
| 7 | Application form | Public page a creator fills in without an account |
| 8 | Staff review queue | We see applications in the Command Center and accept or decline |
| 9 | Accept action | Accepting creates the creator's workspace and invites them in |
| 10 | Transactional email | Confirmation on apply, invite on accept (needs an email provider and a verified domain) |
| 11 | Rate card | What a creator charges, stored and editable |
| 12 | Onboarding flow | After accept: profile, rate card, socials, done |
| 13 | Error tracking and analytics | So we know when it breaks and how many people apply |
| 14 | Terms, privacy, agency agreement | Needed before real sign-ups |

**Rough time:** 2 to 3 weeks with one developer part-time.
**New monthly cost:** roughly $25 to $70 (Supabase Pro once real data exists, hosting, email, domain).

---

## Stage 2 — the AI agent and the first payment (~8 pieces)

**Goal:** the first thing creators actually pay for. No video yet.

| # | Piece | What it does |
|---|---|---|
| 15 | AI engine with a spending cap | One place all AI calls go through, metered per creator, hard budget limit |
| 16 | Brief intake | Creator pastes or uploads a campaign brief |
| 17 | Brief summary and checklist | AI turns a brief into a clear list of what is required |
| 18 | Drafting with approval | AI drafts applications and replies; nothing sends without a human approving |
| 19 | Deadlines and daily check-in | A morning email telling the creator what is due |
| 20 | Stripe billing | Plans, checkout, webhooks |
| 21 | Plan limits | A tier only gets what it pays for |
| 22 | Pricing page | Tiers, with gating |

**Rough time:** 3 to 4 weeks.
**This is where the first money comes in.**

---

## Stage 3 — AI editing (~8 pieces)

**Goal:** creator uploads raw footage, gets back a captioned, cut video.

Pieces: video storage, resumable upload, file inspection, transcription, auto-captions, a render worker, job status in the UI, and per-render cost metering.

**Rough time:** 4 to 6 weeks. The biggest and riskiest stage.
**Why:** editing cannot run on normal web hosting. It needs a separate server with real horsepower, and every video costs money to process and to send back out. CreatorCut, as designed, is a desktop app that needs a graphics card — that decision has to be revisited for a web product.

---

## Stage 4 — Assisted and White glove (~8 pieces)

The deals pipeline board (the database table already exists, the screen does not), staff acting on a creator's behalf, agency-exclusive deals, outreach drafting and approval, commission tracking, and a video review tool for our team.

**Rough time:** 3 to 4 weeks.

---

## Stage 5 — Referrals and core group (~4 pieces)

Referral links, tracking, rewards that only pay out when a referred creator is accepted and paying, and a standing score that decides core group membership.

**Rough time:** 1 to 2 weeks. Needs legal review on the reward terms.

---

## Totals

| Stage | Pieces | Rough time |
|---|---|---|
| 1 — front door | 14 | 2–3 weeks |
| 2 — agent + payment | 8 | 3–4 weeks |
| 3 — AI editing | 8 | 4–6 weeks |
| 4 — assisted/white glove | 8 | 3–4 weeks |
| 5 — referrals | 4 | 1–2 weeks |
| **Total** | **~42** | **13–19 weeks part-time** |

---

## Shortest path to the first paying creator

Stages 1 and 2 only: **22 pieces, roughly 5 to 7 weeks part-time.**

That gets a creator who can find us, apply, be accepted, use the AI agent, and pay monthly. Editing comes after, because it is the longest build and the only part with a real per-use cost.

If we want money sooner than that: sell White glove manually first. Do the outreach and editing by hand for a handful of creators, charge them, and use what we learn to build Stage 2. The software can lag the service.

---

## The 3 riskiest pieces

1. **AI editing (Stage 3).** Biggest build, real cost per video, and the existing CreatorCut design is a desktop app, not a web one. If it costs more per video than a creator pays, the tier loses money.
2. **Where briefs and deals come from.** TRYBE has no way for outside apps to connect. Everything starts as paste, upload or forwarded email. If creators will not do that small bit of work, the agent has nothing to work with.
3. **AI spend.** The current rule caps AI at $50/month. Drafting and summarising for many creators will blow past that. Metering has to work before the cap is raised.

---

## What blocks us right now, in order

1. Confirm the one-time Supabase script has been run, and by whom.
2. Both founders sign in; grant the founder role.
3. Open the first pull request to main so CI runs.
4. Pick hosting and buy the domain (founder account + card).
5. Pick an email provider and verify the domain.
6. Decide tier names and prices.
7. Stripe account.
8. Legal review: terms, agency agreement, referral terms, FTC disclosure rules for UGC.

Items 1 to 3 cost nothing and unblock everything else.

---

## Next session prompt for Claude Code

```
Read docs/HANDOFF.md, README.md, docs/AGENCY_PLATFORM_BRIEF.md and
docs/BUILD_PLAN.md, then check the plan against the real code.

Correct anything wrong in Stage 0 or the Stage 1 piece list. Then propose
the Stage 1 pieces in build order, smallest first, each with the schema
change, tests, and screens it needs. Wait for approval before coding.

Then build Stage 1 only, one pull request per piece, following every
working agreement in HANDOFF.md. Prices, commission and referral rewards
are config values: ask, do not invent. No real email sends, no live
Stripe keys, no scrapers, no stored platform passwords.
```
