-- Creator OS schema v2 — migration 1: foundation.
--
-- Security model (docs/TECHNICAL_ASSESSMENT.md §3, §5):
--   * Ownership is organisation-based. Users belong to organisations through
--     org_members; platform staff live in staff_members (service-role write).
--   * Every public table has RLS enabled AND explicit, minimal table/column
--     grants. Supabase's default "grant all to anon/authenticated" is revoked
--     table by table, so a missing policy can never silently expose writes.
--   * Privileged state changes run in SECURITY DEFINER functions with an
--     empty search_path (everything schema-qualified).
--   * Internal helpers live in the `private` schema, which the Data API does
--     not expose.

create schema if not exists private;
revoke all on schema private from public;
grant usage on schema private to authenticated, service_role;

-- Enums -----------------------------------------------------------------------
-- org_role is ordered low → high so `role >= 'admin'` means "admin or owner".
create type public.org_role  as enum ('viewer', 'member', 'admin', 'owner');
create type public.org_kind  as enum ('creator', 'brand', 'agency', 'internal');
create type public.staff_role as enum ('support', 'ops', 'founder');

create type public.platform_kind as enum (
  'marketplace', 'social', 'email', 'payments', 'manual', 'other'
);
create type public.connection_status as enum (
  'pending', 'connected', 'error', 'revoked'
);
create type public.sync_status as enum ('never', 'in_progress', 'ok', 'error');

create type public.opportunity_source as enum (
  'native', 'platform', 'email', 'manual', 'csv'
);
create type public.opportunity_stage as enum (
  'lead', 'applied', 'negotiating', 'won', 'in_production', 'delivered', 'paid', 'lost'
);

-- Off-platform money a creator tracks. Never blended across states and never
-- mixed with the platform ledger (Milestone 7).
create type public.earning_state as enum (
  'potential', 'earned', 'receivable', 'received', 'disputed'
);

create type public.social_network as enum (
  'tiktok', 'instagram', 'youtube', 'x', 'facebook', 'other'
);

-- Shared trigger: updated_at ---------------------------------------------------
create or replace function private.set_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

-- Who is acting? 'user' when a JWT subject is present, 'service' for the
-- service-role key, otherwise 'system' (migrations, SQL editor, cron).
create or replace function private.actor_kind()
returns text
language sql
stable
set search_path = ''
as $$
  select case
    when (select auth.uid()) is not null then 'user'
    when coalesce(
      nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'role', ''
    ) = 'service_role' then 'service'
    else 'system'
  end
$$;
