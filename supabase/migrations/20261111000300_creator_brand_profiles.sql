-- Creator OS schema v2 — migration 4: creator and brand profiles.
--
-- Profiles hang off organisations, not users, so a managed creator, an agency
-- or a brand team all work the same way. A composite FK (org_id, org_kind)
-- pins each profile to an organisation of the right kind at the database
-- level.

create table public.creator_profiles (
  org_id      uuid primary key,
  org_kind    public.org_kind not null default 'creator' check (org_kind = 'creator'),
  headline    text check (char_length(headline) <= 140),
  bio         text check (char_length(bio) <= 2000),
  niches      text[] not null default '{}' check (cardinality(niches) <= 20),
  languages   text[] not null default '{}' check (cardinality(languages) <= 10),
  country     char(2) check (country ~ '^[A-Z]{2}$'),
  -- 'marketplace' visibility is used from Milestone 9; nothing reads it yet.
  visibility  text not null default 'private' check (visibility in ('private', 'marketplace')),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  foreign key (org_id, org_kind) references public.organizations (id, kind) on delete cascade
);

create table public.creator_social_accounts (
  id             uuid primary key default gen_random_uuid(),
  org_id         uuid not null,
  org_kind       public.org_kind not null default 'creator' check (org_kind = 'creator'),
  network        public.social_network not null,
  handle         text not null check (char_length(handle) between 1 and 100),
  url            text check (url is null or url ~ '^https://'),
  follower_count integer check (follower_count >= 0),
  verified_at    timestamptz, -- set by server-side verification only
  created_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now(),
  foreign key (org_id, org_kind) references public.organizations (id, kind) on delete cascade
);
create unique index creator_social_accounts_unique
  on public.creator_social_accounts (org_id, network, lower(handle));

create table public.brand_profiles (
  org_id      uuid primary key,
  org_kind    public.org_kind not null default 'brand' check (org_kind = 'brand'),
  website     text check (website is null or website ~ '^https?://'),
  industry    text check (char_length(industry) <= 80),
  description text check (char_length(description) <= 2000),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  foreign key (org_id, org_kind) references public.organizations (id, kind) on delete cascade
);

create trigger set_updated_at before update on public.creator_profiles
  for each row execute function private.set_updated_at();
create trigger set_updated_at before update on public.creator_social_accounts
  for each row execute function private.set_updated_at();
create trigger set_updated_at before update on public.brand_profiles
  for each row execute function private.set_updated_at();

create trigger audit after insert or update or delete on public.creator_profiles
  for each row execute function private.audit_row_change();
create trigger audit after insert or update or delete on public.creator_social_accounts
  for each row execute function private.audit_row_change();
create trigger audit after insert or update or delete on public.brand_profiles
  for each row execute function private.audit_row_change();

-- Grants: profile rows are created by create_organization / signup; members
-- may edit content columns only.
revoke all on public.creator_profiles, public.creator_social_accounts,
  public.brand_profiles from anon, authenticated;

grant select on public.creator_profiles to authenticated;
grant update (headline, bio, niches, languages, country) on public.creator_profiles to authenticated;

grant select, delete on public.creator_social_accounts to authenticated;
grant insert (org_id, network, handle, url, follower_count) on public.creator_social_accounts to authenticated;
grant update (handle, url, follower_count) on public.creator_social_accounts to authenticated;

grant select on public.brand_profiles to authenticated;
grant update (website, industry, description) on public.brand_profiles to authenticated;

alter table public.creator_profiles        enable row level security;
alter table public.creator_social_accounts enable row level security;
alter table public.brand_profiles          enable row level security;

create policy creator_profiles_select on public.creator_profiles for select to authenticated
  using (private.has_org_role(org_id, 'viewer') or private.is_staff());
create policy creator_profiles_update on public.creator_profiles for update to authenticated
  using (private.has_org_role(org_id, 'member'))
  with check (private.has_org_role(org_id, 'member'));

create policy creator_social_select on public.creator_social_accounts for select to authenticated
  using (private.has_org_role(org_id, 'viewer') or private.is_staff());
create policy creator_social_insert on public.creator_social_accounts for insert to authenticated
  with check (private.has_org_role(org_id, 'member'));
create policy creator_social_update on public.creator_social_accounts for update to authenticated
  using (private.has_org_role(org_id, 'member'))
  with check (private.has_org_role(org_id, 'member'));
create policy creator_social_delete on public.creator_social_accounts for delete to authenticated
  using (private.has_org_role(org_id, 'member'));

create policy brand_profiles_select on public.brand_profiles for select to authenticated
  using (private.has_org_role(org_id, 'viewer') or private.is_staff());
create policy brand_profiles_update on public.brand_profiles for update to authenticated
  using (private.has_org_role(org_id, 'member'))
  with check (private.has_org_role(org_id, 'member'));
