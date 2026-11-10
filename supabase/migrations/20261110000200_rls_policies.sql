-- Creator OS — schema v1, migration 3 of 3: row-level security stubs.
--
-- The isolation contract (DATABASE_SCHEMA.md / SECURITY_AND_OWNERSHIP.md):
--   * creators read/write only their own rows
--   * brands read/write only their own campaigns and what is addressed to them
--   * founders/admins read all; writes to money and access tables are audited
--     at the application layer (every write also lands in audit_log)
--   * agent jobs execute with the permissions of their owner
--
-- These are STUBS: they encode the ownership shape of every table so T-003+
-- work builds on enforced isolation from day one. They have NOT been tested
-- against a live database yet (acceptance for T-002 includes a negative RLS
-- test once a Supabase project exists). Policies are written for the
-- `authenticated` role; the service role bypasses RLS and is server-only.

-- Helpers --------------------------------------------------------------------
create or replace function public.current_user_role()
returns public.user_role
language sql
stable
security definer
set search_path = public
as $$
  select role from public.users where id = auth.uid()
$$;

create or replace function public.is_founder_or_admin()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select coalesce(public.current_user_role() in ('founder', 'admin'), false)
$$;

-- Enable RLS everywhere -------------------------------------------------------
alter table public.platforms            enable row level security;
alter table public.users                enable row level security;
alter table public.creator_profiles     enable row level security;
alter table public.brand_profiles       enable row level security;
alter table public.team_members         enable row level security;
alter table public.platform_connections enable row level security;
alter table public.campaigns            enable row level security;
alter table public.applications         enable row level security;
alter table public.deals                enable row level security;
alter table public.assignments          enable row level security;
alter table public.scripts              enable row level security;
alter table public.media_assets         enable row level security;
alter table public.edit_projects        enable row level security;
alter table public.edit_jobs            enable row level security;
alter table public.submissions          enable row level security;
alter table public.revisions            enable row level security;
alter table public.earnings             enable row level security;
alter table public.payments             enable row level security;
alter table public.payout_accounts      enable row level security;
alter table public.messages             enable row level security;
alter table public.notifications        enable row level security;
alter table public.agent_jobs           enable row level security;
alter table public.audit_log            enable row level security;
alter table public.feature_flags        enable row level security;

-- Platforms registry: readable by any signed-in user, writable by founders ---
create policy platforms_read   on public.platforms for select
  to authenticated using (true);
create policy platforms_write  on public.platforms for all
  to authenticated using (public.is_founder_or_admin())
  with check (public.is_founder_or_admin());

-- Users: own row, or founder/admin -------------------------------------------
create policy users_select on public.users for select
  to authenticated using (id = auth.uid() or public.is_founder_or_admin());
create policy users_update on public.users for update
  to authenticated using (id = auth.uid() or public.is_founder_or_admin())
  with check (id = auth.uid() or public.is_founder_or_admin());
-- Inserts happen through the auth signup flow (service role).

-- Profiles -------------------------------------------------------------------
create policy creator_profiles_owner on public.creator_profiles for all
  to authenticated using (user_id = auth.uid() or public.is_founder_or_admin())
  with check (user_id = auth.uid() or public.is_founder_or_admin());

create policy brand_profiles_owner on public.brand_profiles for all
  to authenticated using (user_id = auth.uid() or public.is_founder_or_admin())
  with check (user_id = auth.uid() or public.is_founder_or_admin());

-- Team grants are founder/admin territory only.
create policy team_members_admin on public.team_members for all
  to authenticated using (public.is_founder_or_admin())
  with check (public.is_founder_or_admin());
create policy team_members_self_read on public.team_members for select
  to authenticated using (user_id = auth.uid());

-- Platform connections: the owning creator only ------------------------------
create policy platform_connections_owner on public.platform_connections for all
  to authenticated using (creator_id = auth.uid() or public.is_founder_or_admin())
  with check (creator_id = auth.uid() or public.is_founder_or_admin());

-- Campaigns: open campaigns are browsable by creators (marketplace, M3);
-- owners (brand creator of the row, or the assigned creator) see their own.
create policy campaigns_read on public.campaigns for select
  to authenticated using (
    status = 'open'
    or created_by = auth.uid()
    or brand_user_id = auth.uid()
    or public.is_founder_or_admin()
    or exists (
      select 1 from public.assignments a
      where a.campaign_id = campaigns.id and a.creator_id = auth.uid()
    )
  );
create policy campaigns_write on public.campaigns for all
  to authenticated using (
    created_by = auth.uid() or brand_user_id = auth.uid()
    or public.is_founder_or_admin()
  )
  with check (
    created_by = auth.uid() or brand_user_id = auth.uid()
    or public.is_founder_or_admin()
  );

-- Applications / deals / assignments: creator-owned ---------------------------
create policy applications_owner on public.applications for all
  to authenticated using (creator_id = auth.uid() or public.is_founder_or_admin())
  with check (creator_id = auth.uid() or public.is_founder_or_admin());

create policy deals_owner on public.deals for all
  to authenticated using (creator_id = auth.uid() or public.is_founder_or_admin())
  with check (creator_id = auth.uid() or public.is_founder_or_admin());

create policy assignments_owner on public.assignments for all
  to authenticated using (creator_id = auth.uid() or public.is_founder_or_admin())
  with check (creator_id = auth.uid() or public.is_founder_or_admin());

-- Production chain: ownership follows the parent row --------------------------
create policy scripts_via_assignment on public.scripts for all
  to authenticated using (
    public.is_founder_or_admin()
    or exists (
      select 1 from public.assignments a
      where a.id = scripts.assignment_id and a.creator_id = auth.uid()
    )
  )
  with check (
    public.is_founder_or_admin()
    or exists (
      select 1 from public.assignments a
      where a.id = scripts.assignment_id and a.creator_id = auth.uid()
    )
  );

create policy media_assets_owner on public.media_assets for all
  to authenticated using (owner_creator_id = auth.uid() or public.is_founder_or_admin())
  with check (owner_creator_id = auth.uid() or public.is_founder_or_admin());

create policy edit_projects_owner on public.edit_projects for all
  to authenticated using (creator_id = auth.uid() or public.is_founder_or_admin())
  with check (creator_id = auth.uid() or public.is_founder_or_admin());

create policy edit_jobs_via_project on public.edit_jobs for all
  to authenticated using (
    public.is_founder_or_admin()
    or exists (
      select 1 from public.edit_projects p
      where p.id = edit_jobs.edit_project_id and p.creator_id = auth.uid()
    )
  )
  with check (
    public.is_founder_or_admin()
    or exists (
      select 1 from public.edit_projects p
      where p.id = edit_jobs.edit_project_id and p.creator_id = auth.uid()
    )
  );

create policy submissions_owner on public.submissions for all
  to authenticated using (creator_id = auth.uid() or public.is_founder_or_admin())
  with check (creator_id = auth.uid() or public.is_founder_or_admin());

create policy revisions_via_submission on public.revisions for all
  to authenticated using (
    public.is_founder_or_admin()
    or exists (
      select 1 from public.submissions s
      where s.id = revisions.submission_id and s.creator_id = auth.uid()
    )
  )
  with check (
    public.is_founder_or_admin()
    or exists (
      select 1 from public.submissions s
      where s.id = revisions.submission_id and s.creator_id = auth.uid()
    )
  );

-- Money ----------------------------------------------------------------------
create policy earnings_owner on public.earnings for all
  to authenticated using (creator_id = auth.uid() or public.is_founder_or_admin())
  with check (creator_id = auth.uid() or public.is_founder_or_admin());

create policy payments_via_earning on public.payments for all
  to authenticated using (
    public.is_founder_or_admin()
    or exists (
      select 1 from public.earnings e
      where e.id = payments.earning_id and e.creator_id = auth.uid()
    )
  )
  with check (
    public.is_founder_or_admin()
    or exists (
      select 1 from public.earnings e
      where e.id = payments.earning_id and e.creator_id = auth.uid()
    )
  );

create policy payout_accounts_owner on public.payout_accounts for all
  to authenticated using (creator_id = auth.uid() or public.is_founder_or_admin())
  with check (creator_id = auth.uid() or public.is_founder_or_admin());

-- Messages / notifications / agent jobs ---------------------------------------
create policy messages_owner on public.messages for all
  to authenticated using (creator_id = auth.uid() or public.is_founder_or_admin())
  with check (creator_id = auth.uid() or public.is_founder_or_admin());

create policy notifications_owner on public.notifications for all
  to authenticated using (user_id = auth.uid() or public.is_founder_or_admin())
  with check (user_id = auth.uid() or public.is_founder_or_admin());

create policy agent_jobs_owner on public.agent_jobs for all
  to authenticated using (owner_user_id = auth.uid() or public.is_founder_or_admin())
  with check (owner_user_id = auth.uid() or public.is_founder_or_admin());

-- Audit log: founders/admins read; nobody writes from a client. Inserts are
-- service-role only (server-side), and the append-only trigger in migration 2
-- blocks UPDATE/DELETE for every role including service.
create policy audit_log_read on public.audit_log for select
  to authenticated using (public.is_founder_or_admin());

-- Feature flags: readable by signed-in users, writable by founders/admins ----
create policy feature_flags_read on public.feature_flags for select
  to authenticated using (true);
create policy feature_flags_write on public.feature_flags for all
  to authenticated using (public.is_founder_or_admin())
  with check (public.is_founder_or_admin());
