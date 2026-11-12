# Handoff — read this first

For any founder (or Claude Code session) picking up Creator OS. Last updated
2026-11-12.

## Where things stand

- **Milestone 1 (secure foundation) is built** on branch
  `claude/vigilant-mendel-39afsp`. Status table: [`README.md`](../README.md).
- **Architecture, risks, full database design, roadmap:**
  [`TECHNICAL_ASSESSMENT.md`](TECHNICAL_ASSESSMENT.md). Approved by the founders
  on 2026-11-11 with these decisions:
  1. The old v1 schema was replaced (never used for real data).
  2. Monorepo (pnpm + Turborepo): `apps/web`, `packages/*`, `supabase/`.
  3. **Sequencing: creator operating system first**, then managed services,
     brand campaigns, and the open marketplace last.
  4. All accounts (Supabase, Stripe, hosting) are owned by one founder's
     account; the other founder is invited as a team member.
  5. Founding documents from the earlier VM are still to be added under
     `docs/founding/`.
- **Verified:** lint, typecheck, unit tests, build; all database security tests
  (pgTAP) pass, including on the real Supabase Postgres image on a founder's
  Windows/WSL2 machine.
- **Not yet verified:** a real sign-in against the hosted Supabase project; the
  first GitHub Actions CI run (happens on the first pull request).

## In progress right now — coordinate before touching

- **Hosted Supabase project:** it contained leftovers of the old v1 schema plus 3
  real accounts. The fix is the one-time script
  `supabase/one_time/replace_v1_schema_and_apply.sql`, pasted into the
  dashboard SQL Editor. **Only one person runs it, once.** If you are not sure
  whether it has been run, check the dashboard Table Editor: an `organizations`
  table means it is done. Do not run it (or `supabase db push`) yourself
  without checking with the other founder.
- **Next steps after that:** fill in `apps/web/.env.local`, both founders sign
  in, grant both the founder staff role (SQL snippet in
  [`SETUP.md`](SETUP.md) §3), then open a pull request to `main` so CI runs.

## Known issue on the Windows dev machine

`pnpm db:start` (full local Supabase stack) crashed WSL; starting only the
database (`pnpm exec supabase db start`) works and is enough for
`pnpm db:test`. Likely cause: half the installed RAM is not detected (BIOS shows
16 of 32 GB), so a stick probably needs reseating.

## Working agreements (binding)

- Authorisation lives in the database (RLS + column grants + RPCs). Every
  schema change ships with pgTAP tests; `00_schema_guards.sql` must pass.
- After changing migrations: `pnpm db:types` and
  `bash scripts/db/build-apply-all.sh`.
- Never put secrets in code, docs, or chat. Each founder uses their own logins;
  database passwords stay in a password manager.
- No deploys and no spending without both founders' approval.
- Commit to a branch and open pull requests; do not push straight to `main`.

## Getting set up

Follow [`SETUP.md`](SETUP.md) §1 (WSL2, Docker, Node 24, pnpm). Then:

```bash
gh repo clone creator-os-app/creator-os && cd creator-os
git checkout claude/vigilant-mendel-39afsp   # until it is merged to main
pnpm install
pnpm exec supabase db start && pnpm db:test   # expect: Result: PASS
```

With Claude Code, start it inside the repo folder and ask it to read
`docs/HANDOFF.md`, `README.md` and `docs/TECHNICAL_ASSESSMENT.md` first.
