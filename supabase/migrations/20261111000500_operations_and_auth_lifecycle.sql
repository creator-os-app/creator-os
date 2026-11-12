-- Creator OS schema v2 — migration 6: operations tables and the auth
-- lifecycle (signup provisioning, sign-in audit, user erasure).
--
-- Fixes v1 defect "no user provisioning": every new auth user gets a profile,
-- a personal creator workspace and an owner membership, atomically.

create table public.notifications (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references auth.users (id) on delete cascade,
  org_id        uuid references public.organizations (id) on delete cascade,
  kind          text not null check (char_length(kind) <= 64),
  title         text not null check (char_length(title) <= 200),
  body          text check (char_length(body) <= 2000),
  payload       jsonb not null default '{}'::jsonb,
  scheduled_for timestamptz,
  sent_at       timestamptz,
  read_at       timestamptz,
  created_at    timestamptz not null default now()
);
create index notifications_user_idx on public.notifications (user_id, created_at desc);
create index notifications_org_idx on public.notifications (org_id);
create index notifications_due_idx on public.notifications (scheduled_for) where sent_at is null;

create table public.feature_flags (
  key         text primary key check (key ~ '^[a-z0-9_.]+$'),
  enabled     boolean not null default false,
  value       jsonb not null default '{}'::jsonb,
  description text,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

create trigger set_updated_at before update on public.feature_flags
  for each row execute function private.set_updated_at();
create trigger audit after insert or update or delete on public.feature_flags
  for each row execute function private.audit_row_change();

revoke all on public.notifications, public.feature_flags from anon, authenticated;
grant select on public.notifications to authenticated;
grant update (read_at) on public.notifications to authenticated;
grant select on public.feature_flags to authenticated;

alter table public.notifications enable row level security;
alter table public.feature_flags enable row level security;

create policy notifications_select on public.notifications for select to authenticated
  using (user_id = (select auth.uid()));
create policy notifications_update on public.notifications for update to authenticated
  using (user_id = (select auth.uid()))
  with check (user_id = (select auth.uid()));

create policy feature_flags_select on public.feature_flags for select to authenticated
  using (true);

-- Auth lifecycle ----------------------------------------------------------------
-- Provisioning is a separate function so it serves both new signups (trigger)
-- and accounts that existed before this schema (backfill below).
create or replace function private.provision_user(p_user_id uuid, p_email text, p_meta jsonb)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_name text;
  v_org  uuid;
begin
  if exists (select 1 from public.profiles where id = p_user_id) then
    return; -- already provisioned
  end if;

  v_name := left(coalesce(
    nullif(trim(p_meta ->> 'full_name'), ''),
    nullif(trim(p_meta ->> 'name'), ''),
    nullif(split_part(coalesce(p_email, ''), '@', 1), ''),
    'Creator'
  ), 80);

  insert into public.profiles (id, display_name) values (p_user_id, v_name);

  insert into public.organizations (kind, name, slug, is_personal, created_by)
  values ('creator', v_name, private.make_slug(v_name), true, p_user_id)
  returning id into v_org;

  insert into public.org_members (org_id, user_id, role) values (v_org, p_user_id, 'owner');
  insert into public.creator_profiles (org_id) values (v_org);

  perform private.write_audit('auth.sign_up', 'user', p_user_id::text, v_org, '{}'::jsonb, p_user_id);
end;
$$;

create or replace function private.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
  perform private.provision_user(new.id, new.email, new.raw_user_meta_data);
  return new;
end;
$$;

create or replace function private.handle_user_sign_in()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
  perform private.write_audit('auth.sign_in', 'user', new.id::text, null, '{}'::jsonb, new.id);
  return null;
end;
$$;

-- Erasure: the personal workspace and everything in it go with the user.
-- Shared organisations stay (other members own them); memberships cascade.
-- audit_log keeps the bare user id for accountability (no FK, no PII).
create or replace function private.handle_user_deleted()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
  delete from public.organizations where created_by = old.id and is_personal;
  perform private.write_audit('auth.user_deleted', 'user', old.id::text);
  return old;
end;
$$;

revoke all on function private.provision_user(uuid, text, jsonb) from public;
revoke all on function private.handle_new_user() from public;
revoke all on function private.handle_user_sign_in() from public;
revoke all on function private.handle_user_deleted() from public;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function private.handle_new_user();

create trigger on_auth_user_signed_in
  after update of last_sign_in_at on auth.users
  for each row
  when (new.last_sign_in_at is distinct from old.last_sign_in_at)
  execute function private.handle_user_sign_in();

create trigger on_auth_user_deleted
  before delete on auth.users
  for each row execute function private.handle_user_deleted();

-- Backfill: accounts created before this migration get the same workspace a
-- new signup gets. Idempotent (provision_user skips provisioned users).
do $$
declare
  u record;
begin
  for u in select id, email, raw_user_meta_data from auth.users loop
    perform private.provision_user(u.id, u.email, coalesce(u.raw_user_meta_data, '{}'::jsonb));
  end loop;
end;
$$;
