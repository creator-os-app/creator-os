# Agency Platform Brief and Gap Analysis

Date: 2026-11-11 · Status: **proposed, not approved**. Needs both founders' sign-off because it changes the sequencing approved in `TECHNICAL_ASSESSMENT.md` §6.

Sources: founder brief (Christian), developer call recorded 2026-11-11, `docs/HANDOFF.md`, `README.md`, `docs/TECHNICAL_ASSESSMENT.md` (branch `claude/vigilant-mendel-39afsp`), `docs/creatorcut/00-decisions.md` (branch `claude/serene-faraday-yzinsb`).

## 1. Product in one paragraph

Creator OS becomes an AI-powered agency platform for UGC creators. A creator applies, pays, and the agency takes the job off their plate from A to Z: finding and pitching brands, applying for product, editing, getting videos submitted to platforms (TRYBE first), reviewing uploads that need work, offering agency-exclusive deals, and negotiating higher rates, retainers and larger payouts. Competitors charge about $3k for a manual version. Ours is automated and run by a small staff team through the Command Center. We are an agency operating on TRYBE and intend to stay that way. We are not building a TRYBE replacement and not competing with them. The connector interface stays generic (D-017) only so we are not stuck if TRYBE changes, not as a step toward replacing it.

## 2. What creators see vs what stays internal

| Creators see | Staff only (enforced by RLS, not just hidden in UI) |
|---|---|
| Opportunities found for them, pitches sent, deals won | Brand contact lists and outreach sequences |
| Earnings by state (potential / earned / received) | Negotiation playbooks and prompt templates |
| Feedback on their videos | Agency margin notes |
| Their tier, standing score and referral results | Other creators' data |

Non-negotiable: a creator always sees and approves anything sent or agreed in their name, including rates, contracts, usage rights, and our fee or commission. This matches the existing "approval before external action" rule.

## 3. Modules and gap analysis

Status uses the repo's honesty labels. "Exists" means on branch `claude/vigilant-mendel-39afsp`.

| # | Module | Exists today | Missing | Roadmap home |
|---|---|---|---|---|
| 1 | Onboarding and application | Auth (Implemented), orgs and memberships (Tested), creator profile editing (Implemented) | Application + staff accept/decline flow, rate card UI, portfolio, signed agency agreement with scoped consent (`managed_relationships` is designed in §5A; confirm whether it is in the built migrations) | New, small. Fits after M1 |
| 2 | Opportunity pipeline | `opportunities` and `external_earnings` schema with RLS (Tested) | Board UI, staff entry on behalf of a creator, CSV import, forwarded-email import, morning brief | M2 |
| 3 | Agency-exclusive deals | Nothing | A way for the agency org to own a deal and offer it to selected creators. Simplest route: use the designed `campaigns` + `campaign_invitations` with the agency (kind `agency`/`internal`) as owner, invite-only, core group first | Pulled forward from M6 |
| 4 | AI outreach and negotiation | `threads`/`messages` with approval states (Designed), `packages/ai` (Designed) | AI package with metering and budget caps, pitch/application/counter-offer templates, approval queue, an email sending provider and domain, overnight job runner. **Brand contact data has no source yet** (assessment §4.5) | M3 plus new work |
| 5 | Video review | `media_assets` (Designed) | Upload, storage (R2), a video-capable model call, brief-compliance checklist output | Part of M4 |
| 6 | Editing (CreatorCut) | Decisions and repo research only (P0) | Everything. Note CC-D3 defines CreatorCut as a **local desktop app** (Electron + Python worker on an NVIDIA GPU), not a web feature | Separate track |
| 7 | Platform submission (TRYBE) | Connector interface + TRYBE stub that throws NotImplemented | Assisted submission pack: final file, caption, checklist, deep link, tracked in the pipeline. No scraper, no stored creator passwords | M2 extension |
| 8 | Tiers and billing | `plans`/`subscriptions`/`entitlement_usage` (Designed) | Stripe Billing integration, webhooks, entitlement checks, a one-time flat-fee plan type (current design assumes an interval), commission tracking on won deals | M5, commission needs M7 |
| 9 | Referrals and core group | Nothing | New tables: `referral_codes`, `referrals`, `referral_rewards`, `creator_standing`. Reward triggers only when the referred creator is accepted and paid. Standing score also counts delivery quality and on-time rate | New |

## 4. Conflicts to resolve

1. **Sequencing.** The approved plan is creator OS first and managed services at M6. This brief puts managed services (the agency) at the front. That is a reversal of a decision made on 2026-11-11 and needs both founders to re-approve.
2. **Timeline.** The call estimated 1 to 2 months for the full scope. The assessment's own estimates add up to roughly 20+ weeks for M1 through M7 with one engineering founder. Wednesday can be a demo. It will not be a product that takes real payments and sends real outreach.
3. **Payments provider.** The call suggested Square. The assessment chose Stripe Billing + Connect. Recommendation: stay on Stripe.
4. **TRYBE automation.** The brief asks for uploading on creators' behalf. TRYBE has no public creator API, and most marketplaces forbid scraping and credential sharing. Recommendation: assisted submission (module 7). We are a partner on TRYBE, not a competitor, so anything that looks like scraping or account sharing is off the table — it would put our creators' accounts at risk. If we want deeper integration, we ask TRYBE for it directly.
5. **Web-based vs CreatorCut.** The product is described as web-based, but CreatorCut is a desktop app that needs a GPU. Decide whether editing is (a) a separate download for creators, (b) something staff run in-house as a service, or (c) a later cloud render worker (M4 design).
6. **AI spend.** D-015 caps AI at $50/month. Overnight outreach drafting plus video review for many creators will exceed that. The call estimated $150 to $400 for a first month. The cap needs raising once there is revenue, with per-org metering in place first.
7. **Who approves outbound messages.** If staff approve on a creator's behalf, the creator must have granted that scope in the agency agreement. If creators approve everything, the "we handle it for you" promise is weaker. Recommendation: creator pre-approves a rate floor and message types, staff approve individual sends within those limits, creator approves anything contractual.

## 5. Proposed Wednesday (Nov 18) demo slice

Prerequisites from `HANDOFF.md`, still open: confirm the one-time Supabase script has been run, fill in `.env.local`, both founders sign in, grant founder staff role, open the PR to main so CI runs.

Demo story, running locally, no real sends and no real payments:

1. A creator applies and completes a profile and rate card.
2. Staff accept the creator in the Command Center.
3. Staff add two opportunities and one agency-exclusive deal to that creator's board.
4. The creator sees the board, moves a card, and sees an earnings summary.
5. One AI-drafted brand pitch appears in an approval queue (draft and approve only, nothing leaves the system).
6. The creator's referral link and standing score are visible, with tiers shown on a pricing page (Stripe in test mode, or static).

Explicitly out of the demo: video upload and review, CreatorCut, TRYBE submission, live billing, commission, email sending.

## 6. Decisions needed from founders

- Approve pulling managed services forward (conflict 1).
- Tier names, what each tier includes, and prices. Flat fee, recurring, or both.
- Commission percent on deals the agency lands, if any, and whether it differs by tier.
- Referral reward: credit or cash, amount, and what counts as a successful referral.
- Core group: size, what it unlocks, and how standing is weighted.
- Editing model (conflict 5).
- Where brand contacts come from (module 4).
- Hosting (still open from M1) and when to raise the AI cap (conflict 6).
- Legal review before launch: agency agreement, referral terms, FTC disclosure rules for UGC.

## 7. Kickoff prompt for Claude Code

```
Read docs/HANDOFF.md, README.md, docs/TECHNICAL_ASSESSMENT.md and
docs/AGENCY_PLATFORM_BRIEF.md. Follow every working agreement in HANDOFF.md.

Step 1 (no code): verify the gap analysis in section 3 of the brief against the
actual migrations and code on this branch. Correct anything that is wrong. List
any founder decision from section 6 that blocks the Wednesday demo slice.

Step 2: propose a task list for the demo slice in section 5, smallest first, each
with the schema change, pgTAP tests, RPCs and UI it needs. Wait for approval.

Step 3: build it on a new branch off claude/vigilant-mendel-39afsp, one pull
request per task. Tier prices, commission and referral rewards are config values:
ask, do not invent. No real email sends, no live Stripe keys, no scrapers, no
stored platform passwords. Update the README honesty labels as you go.
```
