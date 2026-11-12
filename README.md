# Creator OS

The operating system for UGC creators and the brands that hire them. Web-first,
connector-first: TRYBE, Aspire, direct email deals and others plug in as
connectors; the core stays platform-neutral.

- **New to the project? Start with [`docs/HANDOFF.md`](docs/HANDOFF.md).**
- Architecture, product risks, full database design and roadmap:
  [`docs/TECHNICAL_ASSESSMENT.md`](docs/TECHNICAL_ASSESSMENT.md)
- **Founder setup checklist (accounts, Supabase, Google sign-in, staff role):**
  [`docs/SETUP.md`](docs/SETUP.md)

Nothing is deployed. Spend to date: $0.

## Milestone 1 — Secure Foundation: status

Honesty labels: _Designed → Implemented → Tested → Working (verified against a
real Supabase project) → Deployed._

| Piece                                                                                           | Status                                                                                                                                                                         |
| ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| pnpm + Turborepo monorepo                                                                       | **Tested** — install, lint, typecheck, unit tests, build pass                                                                                                                  |
| Schema v2 core: orgs & memberships, staff, profiles, creator pipeline, earnings tracking, audit | **Tested** — 6 migrations apply cleanly; all 81 pgTAP tests pass on the real Supabase Postgres image (`supabase db start` + `supabase test db`, founder's machine, 2026-11-11) |
| RLS + column grants + RPCs for every privileged change                                          | **Tested** — includes regression tests for each defect found in schema v1, and the tests were confirmed to fail when security is deliberately weakened                         |
| Database-enforced audit log (append-only, trigger-written, survives user deletion)              | **Tested**                                                                                                                                                                     |
| Sign-in: email magic link + Google (`@supabase/ssr`), protected `/app`                          | **Implemented** — builds, routes/redirects/headers smoke-tested; real sign-in needs the Supabase project from `docs/SETUP.md`                                                  |
| Workspaces: switcher, create brand/agency/creator workspace, invitations, roles                 | **Implemented** (UI) on top of **Tested** RPCs                                                                                                                                 |
| Creator & brand profile editing                                                                 | **Implemented**                                                                                                                                                                |
| Command Center (staff only): counts + audit log                                                 | **Implemented**                                                                                                                                                                |
| CI (GitHub Actions): app checks + real Supabase stack running the pgTAP suite                   | **Implemented** — first run happens on the first pull request                                                                                                                  |
| Hosting decision spike (Cloudflare Workers/OpenNext vs Vercel Pro)                              | **Not started** — needs a founder-owned hosting account                                                                                                                        |

Not built yet (later milestones): deal pipeline board, CSV/email import, AI
scripting, video pipeline, billing, campaigns, payments, synthetic UGC.

## Layout

```
apps/web               Next.js 16 web app (App Router)
packages/db            TypeScript types generated from the database schema
packages/domain        Shared business rules (money, stages, roles) + unit tests
packages/connectors    Platform connector interface; TRYBE stub
supabase/migrations    Schema v2 (the source of truth)
supabase/tests         pgTAP tests: isolation, escalation, money, erasure, guards
scripts/db             Docker-free database test runner (Supabase shim)
docs/                  Assessment, setup guide
```

## Develop

Requirements: Node 24 (`.nvmrc`; 22+ works), pnpm 10, Docker (for the local
Supabase stack). On Windows, work inside WSL2.

```bash
pnpm install
pnpm db:start                    # local Supabase; prints URL + keys + mail catcher
cp apps/web/.env.example apps/web/.env.local   # paste the URL + publishable key
pnpm dev                         # http://localhost:3000
```

Sign in with any email; the link arrives in the local mail catcher
(http://127.0.0.1:54324).

| Command              | What it does                                                            |
| -------------------- | ----------------------------------------------------------------------- |
| `pnpm check`         | format check, lint, typecheck, unit tests (run before every push)       |
| `pnpm build`         | production build                                                        |
| `pnpm db:reset`      | rebuild local database from migrations + seed                           |
| `pnpm db:test`       | pgTAP suite against the local Supabase stack                            |
| `pnpm db:test:local` | same suite without Docker (needs a Postgres with pgTAP; see the script) |
| `pnpm db:types`      | regenerate `packages/db` types — run after every migration change       |

## Rules that bind this code

- **Authorisation lives in the database.** Every table has RLS and explicit
  column grants; privileged changes go through `SECURITY DEFINER` RPCs. The
  web app never uses the service-role key. `00_schema_guards.sql` fails if a
  table is added without this.
- **Orgs, not users, own data.** Creators, brands and agencies are
  organisations; people are members with roles (`viewer < member < admin <
owner`). Platform staff are a separate, service-role-only table.
- **Connector-first (D-017).** No platform-specific columns; synced rows carry
  `(platform_id, external_id)` and the payload in `raw`. Synced deals are
  private to the creator's workspace.
- **Money:** `bigint` minor units + ISO currency; states are never blended.
  Off-platform tracking (`external_earnings`) is separate from the future
  platform ledger.
- **Approval before external action:** AI-drafted messages are never sent
  without a human approving them.
- **Secrets:** never in code, docs or chat. Credentials are stored by
  reference (`credentials_ref`), unreadable by clients.
- **No spend or deploys without founder approval.**
