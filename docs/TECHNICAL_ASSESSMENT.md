# Creator OS — Technical Assessment & Milestone 1 Proposal

Date: 2026-11-11 · Status: **approved 2026-11-11** — rewrite migrations,
monorepo restructure, creator-OS-first sequencing, all accounts owned by the
technical founder. Milestone 1 implementation status lives in the README.

---

## 1. Environment inspection

### 1.1 Windows development machine — NOT inspected

This assessment ran in a cloud Linux container (Claude Code on the web). No
Windows machine was reachable: no Remote Control folders are shared with this
session, and the Desktop Commander tool runs inside the same Linux container.
**Nothing about the Windows machine is known.** To get it checked, run the
script in Appendix A in PowerShell and paste the output, or share a folder
via the Claude desktop app (Settings → Claude Code → Remote Control).

### 1.2 Cloud container (where this session ran)

| Tool                                | Version                            | Notes                                                                            |
| ----------------------------------- | ---------------------------------- | -------------------------------------------------------------------------------- |
| Node                                | 22.23.4                            | `engines: >=20` satisfied. README says dev VM used Node 24 — pin one (`.nvmrc`). |
| npm / pnpm / yarn / bun             | 10.9.9 / 10.28.0 / 1.22.22 / 1.4.4 |                                                                                  |
| git                                 | 2.43.0                             |                                                                                  |
| PostgreSQL client + server binaries | 16.15                              | Used below to execute the migrations.                                            |
| Docker                              | 29.9.2                             | Required by `supabase start`.                                                    |
| FFmpeg                              | 6.1.1                              |                                                                                  |
| Python                              | 3.13                               |                                                                                  |
| **Supabase CLI**                    | **missing**                        | Add as a devDependency (`supabase` npm package).                                 |

Hardware: 4 vCPU, 15 GiB RAM. Adequate for web/DB development; not
representative of production video workers.

### 1.3 Required on the Windows machine (to verify)

Node LTS (22 or 24, matching `.nvmrc`), pnpm, Git for Windows, **WSL2 +
Docker Desktop** (Supabase local stack needs Docker), Supabase CLI, FFmpeg
(for local render testing), VS Code. For Expo later: Android Studio
(emulator) and Expo Go on a physical phone; iOS builds go through EAS (no
Mac required). Recommendation: do day-to-day dev **inside WSL2**, not native
Windows — file watching, shell scripts and Supabase tooling are markedly
more reliable there.

---

## 2. Existing repository (`creator-os-app/creator-os`)

### 2.1 What exists — verified this session

| Piece                                                     | Verified status                                                                                                        |
| --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Next.js 15.1.12 / React 19 skeleton, 4 placeholder routes | `npm ci`, `npm run typecheck`, `npm run build` **pass**                                                                |
| Supabase migrations (3 files, 24 tables, RLS)             | **Executed successfully** against a throwaway PostgreSQL 16 with a minimal `auth` stub (first time they have ever run) |
| Connector interface + TRYBE stub                          | Typechecks; all methods throw `NotImplemented` (as documented)                                                         |
| Auth, data access, tests, CI, lint                        | **Do not exist**                                                                                                       |

### 2.2 Defects found

**Security — confirmed by executing the migrations and probing RLS as an
`authenticated` user:**

1. **Privilege escalation (critical).** `users_update` lets a user update
   their own row, including `role`. Probe: a creator ran
   `update users set role='founder'` → succeeded → immediately read every
   user row. Any signed-up user becomes a founder.
2. **Self-issued money (critical).** `earnings_owner` / `payments_via_earning`
   are `for all`. Probe: a creator inserted a `received` earning of $9,999.99.
   Ledger rows must be server-written only.
3. **Anyone can publish campaigns.** Probe: a creator inserted an `open`
   campaign; a second creator could read it. Combined with `status='open'`
   being publicly readable, **connector-synced campaigns from one creator's
   private TRYBE account would be visible to every user** (including `raw`).
4. **Self-approval.** Creators can update their own `applications.status` to
   `approved`, set `approved_by` on their own messages/agent jobs, and insert
   assignments onto arbitrary campaigns — which then grants read access to
   that campaign via `campaigns_read`.
5. **Brands are locked out.** No policy lets a brand see applications,
   submissions or revisions on its own campaigns. The brand side cannot work.
6. **User deletion is impossible.** Probe: deleting a user referenced by
   `audit_log` fails on the FK, and the append-only trigger also blocks
   cascades. GDPR/CCPA erasure requests could not be honoured.
7. No `auth.users → public.users` provisioning trigger; signup would leave
   users without a row and every RLS check would fail closed.

**Correctness / maintainability:**

- Money columns are `integer` (max ≈ $21.4M per row in cents). Use `bigint`.
- Several `status text` columns have no check constraint (`deals`,
  `edit_projects`, `edit_jobs`, `revisions`, `users`, `payout_accounts`).
- `unique (creator_id, platform_id, external_account_id)` does not prevent
  duplicates when `external_account_id` is null (NULLs are distinct).
- Global `(platform_id, external_id)` uniqueness on campaigns means two
  creators syncing the same external campaign collide.
- Soft-delete (`deleted_at`) is not respected by any RLS policy.
- Most foreign keys are unindexed.
- `npm run lint` is defined but ESLint is not installed.
- README is stale ("pushing awaits token" — the code is on GitHub).
- README references founding docs (`PRODUCT_REQUIREMENTS.md`,
  `SECURITY_AND_OWNERSHIP.md`, `DATABASE_SCHEMA.md`, `TASK_BOARD`, decisions
  D-012…D-017) that are **not in the repository**. They should be committed
  to `docs/` so decisions are reviewable alongside code.

Because the migrations have never run against any real database, they can be
rewritten rather than patched with follow-up migrations. **This requires
founder approval** (it replaces existing files).

---

## 3. Architecture evaluation

### 3.1 Keep

- **Supabase/Postgres** with RLS as the authorization backstop.
- **Next.js + TypeScript** for web.
- **Connector-first core (D-017)**, money as integer cents with separated
  states, approval-before-send, append-only audit log, secrets by reference.
  These are good decisions.

### 3.2 Change or add

| Area                       | Current / proposed                | Recommendation                                                                                                                                                                                                                   | Why                                                                                                                                                                                   |
| -------------------------- | --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Repo shape                 | Single Next.js app                | **pnpm + Turborepo monorepo**: `apps/web`, `apps/mobile` (later), `services/media-worker`, `packages/db` (generated types), `packages/domain`, `packages/ai`, `packages/connectors`, `supabase/`                                 | Expo and the web app must share types and domain logic; video workers cannot live in Next.js.                                                                                         |
| Tenancy                    | One role per user; brand = 1 user | **Organizations + memberships**; platform staff in a separate table                                                                                                                                                              | Brands have teams, agencies manage creators, managed services act on behalf of creators. A person can be a creator _and_ a brand member. Role-on-user is the root cause of defect #1. |
| Writes                     | Direct table writes from client   | **Client reads via RLS; state-changing writes via server actions / RPC** that validate transitions and write `audit_log` in one transaction                                                                                      | Money, approvals and status machines cannot be safely guarded by RLS alone.                                                                                                           |
| Native vs synced campaigns | One `campaigns` table             | **Split**: `campaigns` (native marketplace, brand-owned) vs `opportunities` (a creator's private pipeline item, from any source)                                                                                                 | Fixes defect #3 structurally; synced data is never marketplace data.                                                                                                                  |
| Background jobs            | `agent_jobs` table only           | **Postgres-backed queue** (Supabase Queues / pgmq, or pg-boss) + a Node worker                                                                                                                                                   | One fewer vendor, transactional enqueue, cheap.                                                                                                                                       |
| Video                      | FFmpeg (unspecified host)         | **Separate containerised Node + FFmpeg worker** on pay-per-use compute (Fly.io Machines, Modal, or Cloud Run); **Cloudflare R2** for media storage                                                                               | FFmpeg cannot run on Vercel/Cloudflare serverless. R2 has no egress fees — video egress is the cost that kills UGC platforms.                                                         |
| Web hosting                | Cloudflare Pages (D-012)          | **Cloudflare Workers via OpenNext** _or_ Vercel Pro (~$20/mo). Decide in Milestone 1 with a deploy spike.                                                                                                                        | Next.js 15 on Cloudflare requires the OpenNext adapter (not plain Pages); some Node APIs are unavailable.                                                                             |
| Supabase plan              | Free tier                         | Free for development; **Pro (~$25/mo) before any real user data**                                                                                                                                                                | Free projects pause when idle and have no daily backups.                                                                                                                              |
| AI                         | "Provider abstraction"            | `packages/ai`: one interface (text, structured output, transcription, embeddings), per-call **metering to `ai_usage`** with org + feature attribution, hard budget caps enforced server-side, prompt templates versioned in code | Cost control (D-015 $50/mo cap) needs enforcement, not intent.                                                                                                                        |
| Payments                   | Stripe                            | **Stripe Billing** (subscriptions) + **Stripe Connect Express** (creator payouts, marketplace) — never hold funds ourselves                                                                                                      | Avoids money-transmitter licensing; Stripe handles KYC/1099s.                                                                                                                         |
| Mobile                     | Expo                              | **Responsive web first; Expo app at Milestone 4** focused on capture, upload, notifications, approvals                                                                                                                           | Doubling UI surface before product-market fit slows two founders down; the monorepo keeps the door open.                                                                              |
| Quality                    | none                              | Vitest, Playwright, **pgTAP RLS tests**, ESLint, GitHub Actions CI, Sentry                                                                                                                                                       | RLS bugs like the ones above must be caught automatically.                                                                                                                            |

---

## 4. Weaknesses in the product blueprint

1. **Scope.** Eleven product lines for two founders is three companies: a
   creator SaaS, a two-sided marketplace, and a production agency. Recommend
   sequencing: **(a) creator operating system (single-player, valuable on
   day one) → (b) managed services/human UGC sold manually, run through the
   tool → (c) brand campaigns → (d) open marketplace.** A marketplace needs
   both sides; a single-player tool does not.
2. **Connectors to third-party marketplaces.** TRYBE has no public creator
   API; most marketplaces forbid scraping and credential sharing in their
   ToS. Plan for **manual entry, CSV import and email parsing** (creator-
   forwarded deal emails via an inbound address, or Gmail OAuth — which
   requires Google's restricted-scope security assessment, a real cost/time
   item). Do not build scrapers.
3. **Synthetic AI UGC — legal exposure.** The FTC's 2024 rule on fake
   reviews/testimonials covers AI-generated testimonials; TikTok and Meta
   require AI-content labels; several US states regulate digital replicas
   and synthetic performers. Required controls: mandatory disclosure label
   per asset (enforced at the database level), **no real-person likeness
   without a signed, revocable, scoped consent record**, provenance
   (C2PA) metadata, brand acknowledgement before delivery, and never
   presenting synthetic content as a genuine customer experience. Get a
   lawyer's review before launch.
4. **AI brand communication.** Auto-sending to brands risks a creator's
   reputation and platform accounts. Keep approval-before-send permanently
   for outbound messages; automation should draft, triage and remind.
5. **"AI brand deal discovery".** Undefined data source. Without a licensed
   feed it means either scraping (no) or our own marketplace's campaigns
   (needs supply). Start with matching over campaigns/opportunities we
   legitimately hold.
6. **Content rights.** UGC value lives in usage rights (paid ads,
   whitelisting/Spark Ads, duration, territory, exclusivity). The blueprint
   does not model them; disputes will come from here. Modelled below.
7. **Marketplace payments & tax.** Brand pays → platform fee → creator
   payout requires Connect, refunds/dispute flow, and 1099 handling.
8. **Unit economics of video.** Per-minute transcription, render compute,
   storage and egress must be metered per org from day one and tied to plan
   entitlements.
9. **Trust & safety.** Identity verification for creators, brand
   verification, content moderation for uploads, abuse reporting.

---

## 5. Database design (target schema v2)

Conventions: `uuid` PKs (`gen_random_uuid()`), `created_at`/`updated_at`
everywhere, `deleted_at` on business records, money = `bigint` cents +
`char(3)` currency, enums or check constraints for every status, every FK
indexed, RLS enabled on every table. **Client role may only `select` unless
a policy below says otherwise; all state transitions go through server code
or `security definer` RPCs that also write `audit_log`.**

Ownership key: **U** = owning user, **O** = org members, **S** = staff,
**SRV** = service role only.

### A. Identity & tenancy

| Table                   | Key columns                                                                                           | Access                                |
| ----------------------- | ----------------------------------------------------------------------------------------------------- | ------------------------------------- |
| `profiles`              | id = auth.users.id, display_name, avatar_key, timezone, locale, onboarding_state                      | U read/update (no privileged columns) |
| `organizations`         | id, kind (`creator_studio`/`brand`/`agency`/`internal`), name, slug, verified_at, billing_customer_id | O read; owner/admin update            |
| `org_members`           | org_id, user_id, role (`owner`/`admin`/`member`/`viewer`), unique(org_id,user_id)                     | O read; owner/admin manage via RPC    |
| `org_invitations`       | org_id, email, role, token_hash, expires_at, accepted_at                                              | O admin                               |
| `staff_members`         | user_id, role (`founder`/`ops`/`support`), granted_by, revoked_at                                     | **SRV write**, S read                 |
| `managed_relationships` | agency_org_id, creator_org_id, scopes[], consented_at, revoked_at                                     | both orgs read                        |

Every creator gets a personal `creator_studio` org at signup (trigger on
`auth.users`), so all ownership is org-based and managed services work
without special cases.

### B. Creators

| Table                     | Key columns                                                                                                                                     |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `creator_profiles`        | org_id (unique), headline, bio, niches[], languages[], location_country, demographics jsonb, availability, visibility (`private`/`marketplace`) |
| `creator_social_accounts` | org_id, network, handle, url, follower_count, verified_at, last_refreshed_at                                                                    |
| `creator_rate_cards`      | org_id, deliverable_type, price_cents, currency, includes_usage jsonb                                                                           |
| `portfolio_items`         | org_id, media_asset_id, title, tags[], is_public                                                                                                |
| `likeness_consents`       | creator_org_id, subject_user_id, scope jsonb (uses, brands, duration, territory), signed_document_key, signed_at, expires_at, revoked_at        |

### C. Brands

| Table              | Key columns                                                                                                        |
| ------------------ | ------------------------------------------------------------------------------------------------------------------ |
| `brand_profiles`   | org_id (unique), website, industry, description, logo_key                                                          |
| `brand_products`   | org_id, name, url, description, claims jsonb, restricted_claims jsonb, research jsonb (AI product research output) |
| `brand_guidelines` | org_id, product_id?, dos[], donts[], tone, mandatory_disclosures[]                                                 |

### D. Native marketplace & campaigns

| Table                   | Key columns                                                                                                                                                                                                                                                        |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `campaigns`             | brand_org_id, product_id, title, brief jsonb, production_mode (`human`/`synthetic`/`either`), visibility (`private`/`invite_only`/`public`), status (`draft`/`published`/`paused`/`closed`/`archived`), budget_cents, currency, application_deadline, published_at |
| `campaign_deliverables` | campaign_id, type (video/photo/hook-pack…), quantity, duration_s, aspect_ratio, price_cents, usage_terms_id                                                                                                                                                        |
| `campaign_invitations`  | campaign_id, creator_org_id, status, message                                                                                                                                                                                                                       |
| `applications`          | campaign_id, creator_org_id, pitch, proposed_price_cents, status (`submitted`/`shortlisted`/`accepted`/`declined`/`withdrawn`), decided_by, decided_at — creator inserts/withdraws own; **brand decides via RPC**                                                  |
| `usage_terms`           | channels[] (organic/paid/whitelisting), duration_days, territories[], exclusivity jsonb, raw_footage bool                                                                                                                                                          |
| `agreements`            | campaign_id?, order_id?, brand_org_id, creator_org_id, terms_snapshot jsonb, total_cents, status, brand_signed_at, creator_signed_at, document_key                                                                                                                 |
| `assignments`           | agreement_id, deliverable_id, creator_org_id, due_at, status (`not_started`/`scripting`/`filming`/`editing`/`in_review`/`revision`/`approved`/`cancelled`)                                                                                                         |

### E. Creator pipeline (private; replaces connector-synced campaigns)

| Table                  | Key columns                                                                                                                                                                                                                                                                                                                                                               |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `platforms`            | slug, name, kind, capabilities jsonb (as today)                                                                                                                                                                                                                                                                                                                           |
| `platform_connections` | creator_org_id, platform_id, external_account_id, status, credentials_ref, last_sync_* — unique `(creator_org_id, platform_id, coalesce(external_account_id,''))`                                                                                                                                                                                                         |
| `opportunities`        | creator_org_id, source (`native`/`platform`/`email`/`manual`/`csv`), platform_id?, connection_id?, external_id?, campaign_id? (if native), brand_name, title, brief, offered_cents, currency, stage (`lead`/`applied`/`negotiating`/`won`/`in_production`/`delivered`/`paid`/`lost`), due_at, raw jsonb, sync_state — unique `(creator_org_id, platform_id, external_id)` |
| `sync_runs`            | connection_id, started_at, finished_at, status, counts jsonb, error                                                                                                                                                                                                                                                                                                       |

All of E is visible **only** to the creator org (and consenting managing
agency). Never to other users.

### F. Production (scripts, media, editing)

| Table            | Key columns                                                                                                                                                                                                                                                                              |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scripts`        | assignment_id or opportunity_id, kind (hook/script/shot_list), version, body, ai_generation_id?, status (`draft`/`approved`)                                                                                                                                                             |
| `media_assets`   | owner_org_id, kind (original/proxy/render/broll/image/audio/caption), storage_bucket, storage_key, mime, bytes, duration_ms, width, height, probe jsonb (ffprobe incl. color/HDR), sha256, is_original (immutable via trigger), moderation_status, provenance jsonb (C2PA), is_synthetic |
| `transcripts`    | media_asset_id, provider, language, words jsonb (word-level timings), ai_generation_id                                                                                                                                                                                                   |
| `edit_projects`  | assignment_id/opportunity_id, owner_org_id, edl jsonb (versioned schema), edl_version, template_id                                                                                                                                                                                       |
| `edit_templates` | owner_org_id? (null = system), name, caption_style jsonb, layout jsonb                                                                                                                                                                                                                   |
| `render_jobs`    | edit_project_id, stage, status (`queued`/`running`/`succeeded`/`failed`/`cancelled`), attempt, worker_id, output_asset_id, cost_microcents, error, qc_report — **SRV write**, O read                                                                                                     |
| `deliveries`     | assignment_id, media_asset_id, version, submitted_at, is_synthetic, disclosure_label — **check: is_synthetic ⇒ disclosure_label not null**                                                                                                                                               |
| `review_rounds`  | delivery_id, reviewer_user_id, decision (`approved`/`changes_requested`), notes, annotations jsonb (timestamped comments)                                                                                                                                                                |

### G. Synthetic UGC & managed services

| Table                   | Key columns                                                                                                                                                                                                                                                                  |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `service_offerings`     | code, name, mode (`human`/`synthetic`/`managed`), base_price_cents, sla_days, is_active                                                                                                                                                                                      |
| `orders`                | brand_org_id, offering_id, brief jsonb, status (`quote`/`awaiting_payment`/`in_production`/`delivered`/`closed`/`refunded`), assigned_staff_id, assigned_creator_org_id?, total_cents                                                                                        |
| `synthetic_productions` | order_id/assignment_id, avatar_type (`stock`/`licensed_likeness`), likeness_consent_id (**required** if licensed_likeness), model_provider, model_version, prompt_snapshot, disclosure_label (not null), brand_acknowledged_at (not null before delivery), c2pa_manifest_key |

### H. Billing, payouts & money

| Table                 | Key columns                                                                                                                                                                                                                                  |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plans`               | code, audience (creator/brand), price_cents, interval, entitlements jsonb (render minutes, AI credits, seats)                                                                                                                                |
| `subscriptions`       | org_id, plan_id, stripe_subscription_id, status, current_period_end, cancel_at — **SRV write from webhooks**                                                                                                                                 |
| `entitlement_usage`   | org_id, period_start, metric, used — SRV write                                                                                                                                                                                               |
| `connected_accounts`  | org_id, stripe_account_id, charges_enabled, payouts_enabled, requirements jsonb — SRV write                                                                                                                                                  |
| `ledger_accounts`     | owner_org_id?, kind (brand_receivable, creator_payable, platform_revenue, stripe_clearing, refunds…), currency                                                                                                                               |
| `ledger_transactions` | kind, reference_type/id, idempotency_key unique, created_by                                                                                                                                                                                  |
| `ledger_entries`      | transaction_id, account_id, amount_cents bigint (signed) — **constraint trigger: entries per transaction sum to 0**; append-only; SRV write                                                                                                  |
| `payouts`             | creator_org_id, stripe_transfer_id, amount_cents, status                                                                                                                                                                                     |
| `external_earnings`   | creator_org_id, opportunity_id, platform_id, amount_cents, state (`potential`/`earned`/`receivable`/`received`/`disputed`), expected_pay_date, received_at — **creator-entered tracking of off-platform money; never mixed with the ledger** |
| `stripe_events`       | event_id unique, type, payload, processed_at, error — webhook idempotency                                                                                                                                                                    |

### I. Communications

| Table                 | Key columns                                                                                                                                                                                                                     |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `threads`             | org_a_id, org_b_id? (native) or creator_org_id + external counterparty (email/platform), subject, campaign_id?/opportunity_id?/order_id?                                                                                        |
| `thread_participants` | thread_id, org_id/user_id, last_read_at                                                                                                                                                                                         |
| `messages`            | thread_id, author_user_id?, direction, body, attachments jsonb, external_id?, sent_at, status (`draft`/`pending_approval`/`approved`/`sent`/`failed`), ai_generation_id?, approved_by — **send only via server after approval** |
| `inbound_emails`      | creator_org_id, message_id unique, from, subject, parsed jsonb, opportunity_id?                                                                                                                                                 |

### J. AI & automation

| Table                                     | Key columns                                                                                                                                                                                    |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ai_generations`                          | org_id, user_id, feature (script/research/caption/reply/match), provider, model, prompt_template, prompt_version, input_hash, output jsonb, tokens_in/out, cost_microcents, latency_ms, status |
| `ai_budgets`                              | org_id (null = global), period, limit_microcents, used_microcents — checked before every call                                                                                                  |
| `automation_runs` (replaces `agent_jobs`) | org_id, owner_user_id, kind, inputs, status, requires_approval, approved_by, result, entity ref                                                                                                |
| `embeddings` (pgvector, Milestone 5+)     | entity_type, entity_id, model, vector                                                                                                                                                          |

### K. Platform operations

| Table                      | Key columns                                                                                                                                                                             |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `notifications`            | user_id, kind, payload, channel, scheduled_for, sent_at, read_at                                                                                                                        |
| `notification_preferences` | user_id, kind, channels[], quiet_hours                                                                                                                                                  |
| `audit_log`                | actor_user_id (**no FK**; uuid kept for history), actor_kind, org_id, action, entity_type, entity_id, before, after, ip, user_agent, created_at — append-only, partition by month later |
| `idempotency_keys`         | key, scope, response, expires_at                                                                                                                                                        |
| `feature_flags`            | key, value, org overrides                                                                                                                                                               |
| `reports`                  | reporter, entity ref, reason, status (trust & safety)                                                                                                                                   |
| `data_requests`            | user_id, kind (export/erasure), status (privacy compliance)                                                                                                                             |

Storage buckets (R2 or Supabase Storage): `originals` (private, immutable),
`working` (private, lifecycle-expire proxies), `deliveries` (private, signed
URLs), `public-portfolio`. Object keys always prefixed with `org_id/`.

---

## 6. Development sequence

| #     | Milestone                       | Outcome                                                                                                                                                     | Rough size* |
| ----- | ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------- |
| **1** | **Secure foundation** (below)   | Monorepo, schema v2 core, auth, orgs, tested RLS, CI                                                                                                        | 2–3 wks     |
| 2     | Creator pipeline                | Opportunities board (manual + CSV + forwarded email), deadlines, external earnings tracker, 7 AM brief notification                                         | 2–3 wks     |
| 3     | AI scripting & product research | `packages/ai`, metering + budgets, brand/product research, hooks/scripts with versioning & approval                                                         | 2 wks       |
| 4     | Media pipeline v1 + Expo app    | Resumable upload (web + Expo), R2 storage, ffprobe, transcription, auto-captions, burned-in caption render on worker, review links                          | 4–5 wks     |
| 5     | Subscriptions                   | Stripe Billing, plans, entitlements enforced on AI/render usage                                                                                             | 1–2 wks     |
| 6     | Brand side & managed services   | Brand orgs, campaigns (invite-only first), applications, agreements with usage rights, deliveries & review rounds; ops console for managed/human UGC orders | 4 wks       |
| 7     | Payments & payouts              | Stripe Connect, double-entry ledger, brand checkout, creator payouts, refunds                                                                               | 3 wks       |
| 8     | Synthetic UGC                   | Consent records, disclosure enforcement, provenance, provider integration — **after legal review**                                                          | 3 wks       |
| 9     | Open marketplace & discovery    | Public campaigns, creator search, matching (pgvector), messaging between orgs, trust & safety                                                               | ongoing     |

\*Estimates assume one engineering founder full-time with AI assistance and
will be revised after Milestone 1.

---

## 7. Proposed Milestone 1 — Secure Foundation

**Goal:** a codebase both founders can sign into, where tenant isolation is
proven by automated tests, ready for product features.

Scope:

1. Convert to pnpm + Turborepo monorepo (`apps/web`, `packages/db`,
   `packages/domain`, `packages/connectors`, `supabase/`). Existing files are
   moved, not deleted.
2. Rewrite migrations as schema v2 **sections A, B, C, E (core), K**:
   identity, orgs, staff, creator/brand profiles, platforms, connections,
   opportunities, external earnings, audit log, notifications, feature flags.
   Signup trigger creates `profiles` + personal org.
3. RLS + `security definer` RPCs for privileged transitions; generated
   TypeScript types from the schema.
4. **pgTAP test suite** covering every defect in §2.2 (role escalation,
   cross-tenant reads, self-issued money, brand/creator isolation, user
   erasure).
5. Supabase Auth in Next.js (`@supabase/ssr`): email magic link + Google;
   protected routes; org switcher.
6. Server-side audit-log writer used by all mutations.
7. Tooling: ESLint, Prettier, Vitest, Zod env validation, `.nvmrc`,
   GitHub Actions (typecheck, lint, unit, `supabase db reset` + pgTAP).
8. Docs: commit founding docs/decision log into `docs/`; refresh README.
9. Deploy spike (no production deploy without approval): confirm Next.js on
   Cloudflare Workers (OpenNext) vs Vercel Pro.

Acceptance criteria:

- `supabase db reset` applies cleanly in CI; all pgTAP tests pass.
- Each §2.2 security probe has a test that fails on the old schema and
  passes on the new one.
- A new user signs up, gets a personal org, completes a creator profile.
- Founder staff role can be granted **only** via service-role script.
- Two test creators cannot see each other's opportunities/earnings.
- CI is green on every PR.

Spend: **$0** (local Supabase via Docker, GitHub Actions free minutes).

Decisions needed from founders before starting:

1. Approve rewriting the never-executed migrations (replaces 3 files).
2. Approve the monorepo restructure (moves `src/`, `connectors/`).
3. Confirm sequencing in §6 (creator OS first, marketplace later).
4. Which account owns the Supabase/Stripe/Cloudflare projects.
5. Share or commit the founding docs referenced in the README.

---

## Appendix A — Windows environment check (PowerShell, read-only)

```powershell
"OS:       " + (Get-CimInstance Win32_OperatingSystem).Caption + " " + (Get-CimInstance Win32_OperatingSystem).Version
"CPU:      " + (Get-CimInstance Win32_Processor).Name
"Cores:    " + (Get-CimInstance Win32_Processor).NumberOfLogicalProcessors
"RAM GB:   " + [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,1)
"GPU:      " + ((Get-CimInstance Win32_VideoController).Name -join ", ")
Get-PSDrive -PSProvider FileSystem | Select Name,@{n='FreeGB';e={[math]::Round($_.Free/1GB,1)}}
foreach ($t in 'node','npm','pnpm','git','docker','supabase','ffmpeg','python','wsl','code') {
  $c = Get-Command $t -ErrorAction SilentlyContinue
  if ($c) { "$t : " + (& $t --version 2>&1 | Select-Object -First 1) } else { "$t : MISSING" }
}
wsl --status
```
