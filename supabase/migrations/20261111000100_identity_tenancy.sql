-- Creator OS schema v2 — migration 2: identity and tenancy.
--
-- Fixes v1 defect "privilege escalation": there is no role column a user can
-- edit. Org roles live in org_members (no client write grant; changed only by
-- RPCs in migration 3). Platform staff live in staff_members (service-role
-- write only).

-- Profiles: one per auth user. Holds nothing privileged. -----------------------
create table public.profiles (
  id                      uuid primary key references auth.users (id) on delete cascade,
  display_name            text check (char_length(display_name) between 1 and 80),
  avatar_url              text check (avatar_url is null or avatar_url ~ '^https://'),
  timezone                text not null default 'UTC' check (char_length(timezone) <= 64),
  locale                  text not null default 'en' check (char_length(locale) <= 16),
  onboarding_completed_at timestamptz,
  created_at              timestamptz not null default now(),
  updated_at              timestamptz not null default now()
);

-- Organisations ----------------------------------------------------------------
-- Every creator gets a personal 'creator' org at signup (migration 6).
create table public.organizations (
  id          uuid primary key default gen_random_uuid(),
  kind        public.org_kind not null,
  name        text not null check (char_length(name) between 1 and 120),
  slug        text not null unique check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$' and char_length(slug) <= 64),
  is_personal boolean not null default false,
  created_by  uuid references auth.users (id) on delete set null,
  verified_at timestamptz,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  deleted_at  timestamptz,
  -- Target for composite FKs that pin a child row to an org of a given kind.
  unique (id, kind),
  constraint personal_orgs_are_creator check (not is_personal or kind = 'creator')
);
create unique index organizations_one_personal_per_user
  on public.organizations (created_by) where is_personal;
create index organizations_created_by_idx on public.organizations (created_by);

create table public.org_members (
  org_id     uuid not null references public.organizations (id) on delete cascade,
  user_id    uuid not null references auth.users (id) on delete cascade,
  role       public.org_role not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  primary key (org_id, user_id)
);
create index org_members_user_idx on public.org_members (user_id);

-- Invitation tokens are stored hashed (sha256); the raw token is returned once.
create table public.org_invitations (
  id          uuid primary key default gen_random_uuid(),
  org_id      uuid not null references public.organizations (id) on delete cascade,
  email       text not null check (email = lower(email) and email like '%@%'),
  role        public.org_role not null check (role <> 'owner'),
  token_hash  bytea not null unique,
  invited_by  uuid references auth.users (id) on delete set null,
  expires_at  timestamptz not null default now() + interval '7 days',
  accepted_at timestamptz,
  accepted_by uuid references auth.users (id) on delete set null,
  revoked_at  timestamptz,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);
create index org_invitations_org_idx on public.org_invitations (org_id);
create index org_invitations_invited_by_idx on public.org_invitations (invited_by);
create index org_invitations_accepted_by_idx on public.org_invitations (accepted_by);

-- Platform staff (founders, ops, support). No client write path exists.
create table public.staff_members (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  role       public.staff_role not null,
  granted_by uuid references auth.users (id) on delete set null,
  granted_at timestamptz not null default now(),
  revoked_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index staff_members_granted_by_idx on public.staff_members (granted_by);

create trigger set_updated_at before update on public.profiles
  for each row execute function private.set_updated_at();
create trigger set_updated_at before update on public.organizations
  for each row execute function private.set_updated_at();
create trigger set_updated_at before update on public.org_members
  for each row execute function private.set_updated_at();
create trigger set_updated_at before update on public.org_invitations
  for each row execute function private.set_updated_at();
create trigger set_updated_at before update on public.staff_members
  for each row execute function private.set_updated_at();

-- RLS helpers (SECURITY DEFINER so policies can consult membership without
-- recursing through org_members' own policies). -------------------------------
create or replace function private.has_org_role(p_org_id uuid, p_min_role public.org_role)
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1
    from public.org_members m
    join public.organizations o on o.id = m.org_id and o.deleted_at is null
    where m.org_id = p_org_id
      and m.user_id = (select auth.uid())
      and m.role >= p_min_role
  )
$$;

create or replace function private.is_staff()
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1 from public.staff_members s
    where s.user_id = (select auth.uid()) and s.revoked_at is null
  )
$$;

create or replace function private.shares_org_with(p_user_id uuid)
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
  select exists (
    select 1
    from public.org_members mine
    join public.org_members theirs on theirs.org_id = mine.org_id
    where mine.user_id = (select auth.uid()) and theirs.user_id = p_user_id
  )
$$;

revoke all on function private.has_org_role(uuid, public.org_role) from public;
revoke all on function private.is_staff() from public;
revoke all on function private.shares_org_with(uuid) from public;
grant execute on function private.has_org_role(uuid, public.org_role) to authenticated;
grant execute on function private.is_staff() to authenticated;
grant execute on function private.shares_org_with(uuid) to authenticated;

-- Grants (explicit, minimal) ----------------------------------------------------
revoke all on public.profiles, public.organizations, public.org_members,
  public.org_invitations, public.staff_members from anon, authenticated;

grant select on public.profiles to authenticated;
grant update (display_name, avatar_url, timezone, locale, onboarding_completed_at)
  on public.profiles to authenticated;

grant select on public.organizations to authenticated;
grant update (name) on public.organizations to authenticated;

grant select on public.org_members to authenticated;
grant select (id, org_id, email, role, invited_by, expires_at, accepted_at,
  accepted_by, revoked_at, created_at, updated_at)
  on public.org_invitations to authenticated;
grant select on public.staff_members to authenticated;

-- RLS --------------------------------------------------------------------------
alter table public.profiles        enable row level security;
alter table public.organizations   enable row level security;
alter table public.org_members     enable row level security;
alter table public.org_invitations enable row level security;
alter table public.staff_members   enable row level security;

create policy profiles_select on public.profiles for select to authenticated
  using (
    id = (select auth.uid())
    or private.shares_org_with(id)
    or private.is_staff()
  );
create policy profiles_update_self on public.profiles for update to authenticated
  using (id = (select auth.uid()))
  with check (id = (select auth.uid()));

create policy organizations_select on public.organizations for select to authenticated
  using (
    (deleted_at is null and private.has_org_role(id, 'viewer'))
    or private.is_staff()
  );
create policy organizations_update on public.organizations for update to authenticated
  using (private.has_org_role(id, 'admin'))
  with check (private.has_org_role(id, 'admin'));

create policy org_members_select on public.org_members for select to authenticated
  using (private.has_org_role(org_id, 'viewer') or private.is_staff());

create policy org_invitations_select on public.org_invitations for select to authenticated
  using (private.has_org_role(org_id, 'admin') or private.is_staff());

create policy staff_members_select on public.staff_members for select to authenticated
  using (user_id = (select auth.uid()) or private.is_staff());
