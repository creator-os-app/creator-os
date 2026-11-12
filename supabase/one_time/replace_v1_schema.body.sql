-- ---------------------------------------------------------------------
-- One-time cleanup: remove the abandoned v1 schema (T-002, 24 tables).
-- Guarded: aborts unless the public schema holds ONLY v1 tables and the
-- only rows are the v1 platform registry and at most a few audit rows.
-- Auth accounts (auth.users) are NOT touched.
-- ---------------------------------------------------------------------
do $$
declare
  v1_tables text[] := array[
    'platforms','users','creator_profiles','brand_profiles','team_members',
    'platform_connections','campaigns','applications','deals','assignments',
    'scripts','media_assets','edit_projects','edit_jobs','submissions',
    'revisions','earnings','payments','payout_accounts','messages',
    'notifications','agent_jobs','audit_log','feature_flags'];
  t text;
  n bigint;
begin
  for t in select table_name::text from information_schema.tables
            where table_schema = 'public' and table_type = 'BASE TABLE' loop
    if not t = any (v1_tables) then
      raise exception 'Unexpected table public.% found. Nothing was changed. Ask Claude before going further.', t;
    end if;
    execute format('select count(*) from public.%I', t) into n;
    if t = 'platforms' and n <= 20 then continue; end if;
    if t = 'audit_log' and n <= 5 then continue; end if;
    if n > 0 then
      raise exception 'Table public.% contains % rows of data. Nothing was changed. Ask Claude before going further.', t, n;
    end if;
  end loop;

  if to_regclass('public.users') is null then
    raise exception 'The old v1 schema was not found, so this cleanup does not apply. Nothing was changed.';
  end if;

  foreach t in array v1_tables loop
    execute format('drop table if exists public.%I cascade', t);
  end loop;
end;
$$;

drop function if exists public.set_updated_at() cascade;
drop function if exists public.audit_log_append_only() cascade;
drop function if exists public.current_user_role() cascade;
drop function if exists public.is_founder_or_admin() cascade;

drop type if exists public.user_role, public.platform_kind, public.connection_status,
  public.sync_status, public.campaign_status, public.pay_model, public.application_status,
  public.assignment_status, public.script_kind, public.media_kind, public.edit_stage,
  public.submission_status, public.earning_state, public.earning_basis,
  public.message_direction, public.agent_job_status cascade;

-- v1 ran `create extension pgcrypto`; if that landed in public (it does not
-- on hosted Supabase, where pgcrypto lives in `extensions`), move it out so
-- its functions are not exposed through the Data API.
do $$
begin
  if exists (select 1 from pg_extension e join pg_namespace n on n.oid = e.extnamespace
              where e.extname = 'pgcrypto' and n.nspname = 'public') then
    create schema if not exists extensions;
    alter extension pgcrypto set schema extensions;
  end if;
end;
$$;

