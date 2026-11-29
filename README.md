# Creator OS

The platform-agnostic operating system for UGC creators: every brand
platform, one pipeline, one ledger. Web-first (D-014), connector-first
(D-017) — TRYBE is connector #1, not the data model.

**Local working copy.** The company repo lives at
https://github.com/creator-os-app/creator-os (private). This directory is the
T-002 build workspace on the development VM; **pushing awaits Tristen's
one-time GitHub token** (standing rule: fresh scoped token, used once,
discarded). Nothing here is deployed.

## What exists (with honesty labels)

Labels: Designed / Implemented / Tested / Working / Deployed. Nothing in
this repo is beyond **Tested**, and most is less.

| Piece | Label | Notes |
|---|---|---|
| Next.js web app skeleton (`src/`) | **Tested** (local build) | Placeholder routes: `/` (overview), `/dashboard` (creator), `/brand`, `/command-center`. Production build compiles and prerenders all routes; no live data anywhere. |
| Supabase schema v1 (`supabase/migrations/`) | **Tested** (plain PostgreSQL 16 + auth shim; **not** on Supabase) | 4 migrations apply cleanly: 24 tables, RLS on all. `supabase/tests/rls_negative.sql` passes 12/13 checks. Found and fixed two holes (self-promotion to founder; no sign-up row) in migration 4. One open design question: creators can edit their own earnings (see `docs/SUPABASE_SETUP.md`). No Supabase project exists yet. |
| Connector interface (`connectors/types.ts`) | **Implemented** | One common shape for every platform: connect, syncCampaigns, syncSubmissions, syncEarnings, sendMessage + capability flags. |
| TRYBE connector (`connectors/trybe.ts`) | **Implemented** (stub) | Satisfies the interface; every method throws NotImplemented with TODOs. No real API calls, no credentials. |
| Auth (Supabase Auth + roles) | **Designed** | Role model and RLS helpers are in the migrations; no sign-in UI or live auth flow yet. |
| Audit logging | **Implemented** (schema) | audit_log table + append-only trigger in migration 2; founder/admin read policy in migration 3. Application-side write hooks come with T-003. |

## Run it locally

```bash
npm install
cp .env.example .env.local   # placeholders are fine for the skeleton pages
npm run dev                  # http://localhost:3000
npm run typecheck            # tsc --noEmit
npm run build                # production build
```

Verified on the dev VM (Node 24.22.1, 2026-11-10): `npm install` OK,
`npm run typecheck` passes, `npm run build` passes with all four routes
prerendered static. (Next was pinned to 15.1.12, the patched release for
CVE-2025-66478.)

## Database (not yet run)

Migrations live in `supabase/migrations/` and run in filename order:

1. `20261110000000_extensions_and_enums.sql`
2. `20261110000100_core_tables.sql`
3. `20261110000200_rls_policies.sql`

They have **not** been executed: there is no PostgreSQL on the dev VM and no
Supabase project has been created. What remains for T-002 to be called
**Working** (its acceptance criteria):

- Create the free-tier Supabase project (founder decision: which account it
  lives under — see the gap list in the founding docs).
- Run the migrations against it.
- Both founders sign in with the founder role.
- Negative RLS test: a test creator cannot read another creator's rows.
- Audit log shows sign-in and write events.

## Architecture rules that bind this code

- **D-017:** core tables carry no platform-specific columns. Synced entities
  use `(platform_id, external_id)` + `sync_state`; platform payloads live in
  the `raw` jsonb column. New platforms = new connector + registry row.
- **Money discipline:** earnings states (potential / earned / receivable /
  received / disputed) are separate schema states and are never blended in
  any view. Money is integer cents + currency, never floats.
- **Approval before external action:** agent-drafted messages stay unsent
  until a human approves (`requires_approval` / `approved_by`).
- **Secrets:** never in code, docs, or chat. `.env.example` holds
  placeholders only; platform credentials are referenced by pointer
  (`credentials_ref`), never stored in the database.
- **Spend:** $0 so far; AI spend cap $50/month max, target $0 (D-015).
