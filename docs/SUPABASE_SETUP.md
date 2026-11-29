# Supabase setup (T-002 → Working)

Owner of the project: **Tristen's personal Supabase account** (decided 2026-11-29). Revisit before real creator data or a second founder with equal control.

## You do (about 10 minutes)
1. supabase.com → sign in → **New project** (free tier). Name `creator-os`, pick the region closest to you, set a strong database password (store it in your password manager, not in chat or git).
2. Project Settings → API: copy **Project URL** and the **anon (public) key** into `.env.local`. The **service_role key is server-only**: never in the browser, never committed.
3. SQL Editor → run, in order, the four files in `supabase/migrations/` (paste each, Run).
4. Authentication → Providers: enable Email. Sign up with your own email (this creates your `public.users` row as `creator`).
5. SQL Editor → promote yourself once: `update public.users set role = 'founder' where email = 'you@example.com';` (SQL editor runs as the database owner, so the guard allows it).

## Then we do
- Run `supabase/tests/rls_negative.sql` on a **scratch** project (not the real one) and expect only the one `[design decision]` FAIL.
- Add sign-in pages and app-side audit writes (T-003).

## Open decisions
- **Creators editing their own earnings.** Today a creator can set their own `earnings.state` and `amount_cents`. Fine for manual logging of off-platform deals, wrong for platform-synced money. Options: (a) creators read-only, writes via server/connector; (b) allow edits only when `platform_id` is `manual`/`direct`. Recommend (b).
- Same shape on `submissions.status`, `assignments.status`, `messages.approved_by`, `agent_jobs.approved_by`: owners can currently approve their own work. Approval-before-send is a product rule, so these need server-side enforcement before agents can send anything.
- `audit_log.actor_user_id` references `users`; deleting a user with audit rows will fail. Decide retention vs. erasure before launch.

## Local verification (what was run)
PostgreSQL 16 + `supabase/tests/supabase_shim.sql` (stand-in for Supabase roles and `auth`), then the migrations, then `rls_negative.sql`.
