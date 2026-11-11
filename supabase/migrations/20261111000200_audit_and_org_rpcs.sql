-- Creator OS schema v2 — migration 3: audit log and organisation RPCs.
--
-- Audit rows are written by row triggers, not by application code, so every
-- write — from the browser, a server action, the service role or the SQL
-- editor — is recorded and cannot be skipped.
--
-- Fixes v1 defect "user erasure impossible": actor_user_id has no FK, so
-- deleting a user keeps the (pseudonymous) history and does not fail.

create table public.audit_log (
  id            bigint generated always as identity primary key,
  occurred_at   timestamptz not null default now(),
  actor_user_id uuid, -- deliberately no FK (see above)
  actor_kind    text not null check (actor_kind in ('user', 'service', 'system')),
  org_id        uuid, -- deliberately no FK: history outlives the org
  action        text not null,
  entity_type   text not null,
  entity_id     text,
  before        jsonb,
  after         jsonb,
  metadata      jsonb not null default '{}'::jsonb
);
create index audit_log_org_idx    on public.audit_log (org_id, occurred_at desc);
create index audit_log_entity_idx on public.audit_log (entity_type, entity_id, occurred_at desc);
create index audit_log_actor_idx  on public.audit_log (actor_user_id, occurred_at desc);

create or replace function private.audit_log_is_append_only()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  raise exception 'audit_log is append-only' using errcode = '42501';
end;
$$;

create trigger audit_log_no_update_delete
  before update or delete on public.audit_log
  for each row execute function private.audit_log_is_append_only();
create trigger audit_log_no_truncate
  before truncate on public.audit_log
  for each statement execute function private.audit_log_is_append_only();

-- Explicit audit entry (for events that are not row changes, e.g. sign-in).
create or replace function private.write_audit(
  p_action      text,
  p_entity_type text,
  p_entity_id   text,
  p_org_id      uuid default null,
  p_metadata    jsonb default '{}'::jsonb,
  p_actor       uuid default null
)
returns void
language sql
security definer
set search_path = ''
as $$
  insert into public.audit_log (actor_user_id, actor_kind, org_id, action, entity_type, entity_id, metadata)
  values (
    coalesce(p_actor, (select auth.uid())),
    case when p_actor is not null then 'user' else private.actor_kind() end,
    p_org_id, p_action, p_entity_type, p_entity_id, coalesce(p_metadata, '{}'::jsonb)
  );
$$;

-- Generic row-change auditor. Secrets are redacted; no-op updates that only
-- touch updated_at are skipped.
create or replace function private.audit_row_change()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_redact text[] := array['credentials_ref', 'token_hash'];
  v_old    jsonb;
  v_new    jsonb;
  v_row    jsonb;
  v_org    uuid;
begin
  if tg_op in ('UPDATE', 'DELETE') then
    v_old := to_jsonb(old) - v_redact;
  end if;
  if tg_op in ('INSERT', 'UPDATE') then
    v_new := to_jsonb(new) - v_redact;
  end if;
  if tg_op = 'UPDATE' and (v_old - 'updated_at') = (v_new - 'updated_at') then
    return null;
  end if;

  v_row := coalesce(v_new, v_old);
  v_org := coalesce(
    (v_row ->> 'org_id')::uuid,
    case when tg_table_name = 'organizations' then (v_row ->> 'id')::uuid end
  );

  insert into public.audit_log (actor_user_id, actor_kind, org_id, action, entity_type, entity_id, before, after)
  values (
    (select auth.uid()),
    private.actor_kind(),
    v_org,
    tg_table_name || '.' || lower(tg_op),
    tg_table_name,
    coalesce(v_row ->> 'id', v_row ->> 'user_id', v_row ->> 'org_id', v_row ->> 'key'),
    v_old,
    v_new
  );
  return null;
end;
$$;

revoke all on function private.write_audit(text, text, text, uuid, jsonb, uuid) from public;
revoke all on function private.audit_row_change() from public;
revoke all on function private.audit_log_is_append_only() from public;

create trigger audit after insert or update or delete on public.profiles
  for each row execute function private.audit_row_change();
create trigger audit after insert or update or delete on public.organizations
  for each row execute function private.audit_row_change();
create trigger audit after insert or update or delete on public.org_members
  for each row execute function private.audit_row_change();
create trigger audit after insert or update or delete on public.org_invitations
  for each row execute function private.audit_row_change();
create trigger audit after insert or update or delete on public.staff_members
  for each row execute function private.audit_row_change();

revoke all on public.audit_log from anon, authenticated;
grant select on public.audit_log to authenticated;
alter table public.audit_log enable row level security;

create policy audit_log_select on public.audit_log for select to authenticated
  using (
    private.is_staff()
    or (org_id is not null and private.has_org_role(org_id, 'admin'))
  );

-- Slugs ---------------------------------------------------------------------------
create or replace function private.make_slug(p_name text)
returns text
language plpgsql
volatile
set search_path = ''
as $$
declare
  v_base text;
begin
  v_base := regexp_replace(lower(coalesce(p_name, '')), '[^a-z0-9]+', '-', 'g');
  v_base := trim(both '-' from left(trim(both '-' from v_base), 48));
  if v_base = '' then
    v_base := 'org';
  end if;
  return v_base || '-' || substr(replace(gen_random_uuid()::text, '-', ''), 1, 8);
end;
$$;
revoke all on function private.make_slug(text) from public;

-- Organisation RPCs (the only client paths that change membership) -----------
create or replace function private.require_user()
returns uuid
language plpgsql
stable
set search_path = ''
as $$
declare
  v_uid uuid := (select auth.uid());
begin
  if v_uid is null then
    raise exception 'not authenticated' using errcode = '28000';
  end if;
  return v_uid;
end;
$$;
revoke all on function private.require_user() from public;
grant execute on function private.require_user() to authenticated;

create or replace function public.create_organization(p_kind public.org_kind, p_name text)
returns uuid
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_uid uuid := private.require_user();
  v_org uuid;
begin
  if p_kind not in ('creator', 'brand', 'agency') then
    raise exception 'organisation kind % cannot be created here', p_kind using errcode = '42501';
  end if;
  if (select count(*) from public.org_members where user_id = v_uid and role = 'owner') >= 20 then
    raise exception 'organisation limit reached' using errcode = '54000';
  end if;

  insert into public.organizations (kind, name, slug, created_by)
  values (p_kind, trim(p_name), private.make_slug(p_name), v_uid)
  returning id into v_org;

  insert into public.org_members (org_id, user_id, role) values (v_org, v_uid, 'owner');

  if p_kind = 'creator' then
    insert into public.creator_profiles (org_id) values (v_org);
  elsif p_kind = 'brand' then
    insert into public.brand_profiles (org_id) values (v_org);
  end if;

  return v_org;
end;
$$;

create or replace function public.create_org_invitation(
  p_org_id uuid,
  p_email  text,
  p_role   public.org_role
)
returns text
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_uid   uuid := private.require_user();
  v_token text;
  v_email text := lower(trim(p_email));
begin
  if not private.has_org_role(p_org_id, 'admin') then
    raise exception 'only organisation admins can invite' using errcode = '42501';
  end if;
  if p_role = 'owner' then
    raise exception 'invite as admin, then promote to owner' using errcode = '22023';
  end if;
  if exists (select 1 from public.organizations where id = p_org_id and is_personal) then
    raise exception 'personal workspaces cannot have members' using errcode = '42501';
  end if;

  -- Supersede any pending invitation for the same address.
  update public.org_invitations
     set revoked_at = now()
   where org_id = p_org_id and email = v_email
     and accepted_at is null and revoked_at is null;

  v_token := replace(gen_random_uuid()::text, '-', '') || replace(gen_random_uuid()::text, '-', '');

  insert into public.org_invitations (org_id, email, role, token_hash, invited_by)
  values (p_org_id, v_email, p_role, sha256(convert_to(v_token, 'UTF8')), v_uid);

  return v_token;
end;
$$;

create or replace function public.accept_org_invitation(p_token text)
returns uuid
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_uid   uuid := private.require_user();
  v_email text;
  v_inv   public.org_invitations;
begin
  select lower(email) into v_email from auth.users where id = v_uid;

  select * into v_inv
    from public.org_invitations
   where token_hash = sha256(convert_to(coalesce(p_token, ''), 'UTF8'))
     and accepted_at is null and revoked_at is null and expires_at > now()
   for update;

  if v_inv.id is null then
    raise exception 'invitation is invalid or has expired' using errcode = '22023';
  end if;
  if v_inv.email <> v_email then
    raise exception 'this invitation was sent to a different email address' using errcode = '42501';
  end if;

  insert into public.org_members (org_id, user_id, role)
  values (v_inv.org_id, v_uid, v_inv.role)
  on conflict (org_id, user_id)
    do update set role = greatest(public.org_members.role, excluded.role);

  update public.org_invitations
     set accepted_at = now(), accepted_by = v_uid
   where id = v_inv.id;

  return v_inv.org_id;
end;
$$;

create or replace function public.revoke_org_invitation(p_invitation_id uuid)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_org uuid;
begin
  perform private.require_user();
  select org_id into v_org from public.org_invitations where id = p_invitation_id;
  if v_org is null or not private.has_org_role(v_org, 'admin') then
    raise exception 'not allowed' using errcode = '42501';
  end if;
  update public.org_invitations set revoked_at = now()
   where id = p_invitation_id and accepted_at is null and revoked_at is null;
end;
$$;

create or replace function public.set_org_member_role(
  p_org_id  uuid,
  p_user_id uuid,
  p_role    public.org_role
)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_current public.org_role;
begin
  perform private.require_user();
  if not private.has_org_role(p_org_id, 'admin') then
    raise exception 'only organisation admins can change roles' using errcode = '42501';
  end if;

  select role into v_current from public.org_members
   where org_id = p_org_id and user_id = p_user_id for update;
  if v_current is null then
    raise exception 'not a member' using errcode = '22023';
  end if;

  if (p_role = 'owner' or v_current = 'owner') and not private.has_org_role(p_org_id, 'owner') then
    raise exception 'only owners can grant or remove ownership' using errcode = '42501';
  end if;

  if v_current = 'owner' and p_role <> 'owner' and (
    select count(*) from public.org_members where org_id = p_org_id and role = 'owner'
  ) = 1 then
    raise exception 'an organisation must keep at least one owner' using errcode = '23514';
  end if;

  update public.org_members set role = p_role
   where org_id = p_org_id and user_id = p_user_id;
end;
$$;

create or replace function public.remove_org_member(p_org_id uuid, p_user_id uuid)
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_uid     uuid := private.require_user();
  v_current public.org_role;
begin
  select role into v_current from public.org_members
   where org_id = p_org_id and user_id = p_user_id for update;
  if v_current is null then
    raise exception 'not a member' using errcode = '22023';
  end if;

  if p_user_id <> v_uid then
    if not private.has_org_role(p_org_id, 'admin') then
      raise exception 'only organisation admins can remove members' using errcode = '42501';
    end if;
    if v_current = 'owner' and not private.has_org_role(p_org_id, 'owner') then
      raise exception 'only owners can remove an owner' using errcode = '42501';
    end if;
  end if;

  if exists (select 1 from public.organizations where id = p_org_id and is_personal) then
    raise exception 'you cannot leave your personal workspace' using errcode = '42501';
  end if;

  if v_current = 'owner' and (
    select count(*) from public.org_members where org_id = p_org_id and role = 'owner'
  ) = 1 then
    raise exception 'an organisation must keep at least one owner' using errcode = '23514';
  end if;

  delete from public.org_members where org_id = p_org_id and user_id = p_user_id;
end;
$$;

revoke all on function public.create_organization(public.org_kind, text) from public, anon;
revoke all on function public.create_org_invitation(uuid, text, public.org_role) from public, anon;
revoke all on function public.accept_org_invitation(text) from public, anon;
revoke all on function public.revoke_org_invitation(uuid) from public, anon;
revoke all on function public.set_org_member_role(uuid, uuid, public.org_role) from public, anon;
revoke all on function public.remove_org_member(uuid, uuid) from public, anon;
grant execute on function public.create_organization(public.org_kind, text) to authenticated;
grant execute on function public.create_org_invitation(uuid, text, public.org_role) to authenticated;
grant execute on function public.accept_org_invitation(text) to authenticated;
grant execute on function public.revoke_org_invitation(uuid) to authenticated;
grant execute on function public.set_org_member_role(uuid, uuid, public.org_role) to authenticated;
grant execute on function public.remove_org_member(uuid, uuid) to authenticated;
