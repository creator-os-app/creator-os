-- Creator OS schema v2 — migration 5: the creator pipeline.
--
-- Fixes v1 defect "synced campaigns visible to everyone": deals a creator
-- tracks or syncs from another platform are `opportunities`, owned by the
-- creator's organisation and visible only to its members (and staff).
-- Native marketplace campaigns are a separate table (Milestone 6).
--
-- Connector rule (D-017): no platform-specific columns. Synced rows carry
-- (platform_id, external_id) and the platform payload in `raw`.

create table public.platforms (
  id           uuid primary key default gen_random_uuid(),
  slug         text not null unique check (slug ~ '^[a-z0-9_]+$'),
  name         text not null,
  kind         public.platform_kind not null default 'other',
  website_url  text,
  is_active    boolean not null default true,
  capabilities jsonb not null default '{}'::jsonb,
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now()
);

insert into public.platforms (slug, name, kind, website_url) values
  ('trybe',      'TRYBE',          'marketplace', 'https://jointrybe.com'),
  ('aspire',     'Aspire',         'marketplace', 'https://creators.aspireiq.com'),
  ('joinbrands', 'Join Brands',    'marketplace', 'https://joinbrands.com'),
  ('insense',    'Insense',        'marketplace', 'https://insense.pro'),
  ('collabstr',  'Collabstr',      'marketplace', 'https://collabstr.com'),
  ('direct',     'Direct / Email', 'email',       null),
  ('instagram',  'Instagram',      'social',      'https://www.instagram.com'),
  ('tiktok',     'TikTok',         'social',      'https://www.tiktok.com'),
  ('manual',     'Manual entry',   'manual',      null)
on conflict (slug) do nothing;

-- One row per creator account linked on an external platform.
-- credentials_ref is a POINTER into a secret store; no client can read it.
create table public.platform_connections (
  id                  uuid primary key default gen_random_uuid(),
  org_id              uuid not null,
  org_kind            public.org_kind not null default 'creator' check (org_kind = 'creator'),
  platform_id         uuid not null references public.platforms (id),
  external_account_id text,
  external_handle     text check (char_length(external_handle) <= 100),
  status              public.connection_status not null default 'pending',
  credentials_ref     text,
  last_sync_at        timestamptz,
  last_sync_status    public.sync_status not null default 'never',
  last_sync_error     text,
  created_at          timestamptz not null default now(),
  updated_at          timestamptz not null default now(),
  foreign key (org_id, org_kind) references public.organizations (id, kind) on delete cascade,
  unique (id, org_id)
);
-- NULL external_account_id must not allow duplicates (v1 bug).
create unique index platform_connections_unique
  on public.platform_connections (org_id, platform_id, coalesce(external_account_id, ''));
create index platform_connections_platform_idx on public.platform_connections (platform_id);

create table public.sync_runs (
  id            uuid primary key default gen_random_uuid(),
  connection_id uuid not null,
  org_id        uuid not null,
  started_at    timestamptz not null default now(),
  finished_at   timestamptz,
  status        public.sync_status not null default 'in_progress',
  counts        jsonb not null default '{}'::jsonb,
  error         text,
  foreign key (connection_id, org_id) references public.platform_connections (id, org_id) on delete cascade
);
create index sync_runs_connection_idx on public.sync_runs (connection_id, org_id, started_at desc);

create table public.opportunities (
  id             uuid primary key default gen_random_uuid(),
  org_id         uuid not null,
  org_kind       public.org_kind not null default 'creator' check (org_kind = 'creator'),
  source         public.opportunity_source not null default 'manual',
  platform_id    uuid references public.platforms (id),
  connection_id  uuid,
  external_id    text,
  brand_name     text not null check (char_length(brand_name) between 1 and 120),
  title          text not null check (char_length(title) between 1 and 200),
  brief          text check (char_length(brief) <= 10000),
  url            text check (url is null or url ~ '^https?://'),
  offered_cents  bigint check (offered_cents >= 0),
  currency       char(3) not null default 'USD' check (currency ~ '^[A-Z]{3}$'),
  stage          public.opportunity_stage not null default 'lead',
  due_at         timestamptz,
  notes          text check (char_length(notes) <= 10000),
  raw            jsonb not null default '{}'::jsonb,
  sync_state     public.sync_status not null default 'never',
  last_synced_at timestamptz,
  created_by     uuid default auth.uid() references auth.users (id) on delete set null,
  created_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now(),
  deleted_at     timestamptz,
  foreign key (org_id, org_kind) references public.organizations (id, kind) on delete cascade,
  -- A linked connection must belong to the same organisation.
  foreign key (connection_id, org_id) references public.platform_connections (id, org_id),
  unique (id, org_id),
  constraint platform_source_needs_platform check (source <> 'platform' or platform_id is not null),
  constraint external_id_needs_platform check (external_id is null or platform_id is not null)
);
create unique index opportunities_external_unique
  on public.opportunities (org_id, platform_id, external_id) where external_id is not null;
create index opportunities_org_stage_idx on public.opportunities (org_id, stage) where deleted_at is null;
create index opportunities_org_due_idx on public.opportunities (org_id, due_at) where deleted_at is null;
create index opportunities_platform_idx on public.opportunities (platform_id);
create index opportunities_connection_idx on public.opportunities (connection_id, org_id);
create index opportunities_created_by_idx on public.opportunities (created_by);

-- Off-platform money the creator tracks. Informational only; the platform's
-- own money (Milestone 7) is a separate, service-written double-entry ledger.
create table public.external_earnings (
  id                uuid primary key default gen_random_uuid(),
  org_id            uuid not null,
  org_kind          public.org_kind not null default 'creator' check (org_kind = 'creator'),
  opportunity_id    uuid,
  platform_id       uuid references public.platforms (id),
  brand_name        text check (char_length(brand_name) <= 120),
  amount_cents      bigint not null check (amount_cents >= 0),
  currency          char(3) not null default 'USD' check (currency ~ '^[A-Z]{3}$'),
  state             public.earning_state not null default 'potential',
  expected_pay_date date,
  received_at       timestamptz,
  notes             text check (char_length(notes) <= 2000),
  created_by        uuid default auth.uid() references auth.users (id) on delete set null,
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now(),
  deleted_at        timestamptz,
  foreign key (org_id, org_kind) references public.organizations (id, kind) on delete cascade,
  foreign key (opportunity_id, org_id) references public.opportunities (id, org_id) on delete cascade,
  constraint received_has_date check (state <> 'received' or received_at is not null)
);
create index external_earnings_org_state_idx on public.external_earnings (org_id, state) where deleted_at is null;
create index external_earnings_opportunity_idx on public.external_earnings (opportunity_id, org_id);
create index external_earnings_platform_idx on public.external_earnings (platform_id);
create index external_earnings_created_by_idx on public.external_earnings (created_by);

create trigger set_updated_at before update on public.platforms
  for each row execute function private.set_updated_at();
create trigger set_updated_at before update on public.platform_connections
  for each row execute function private.set_updated_at();
create trigger set_updated_at before update on public.opportunities
  for each row execute function private.set_updated_at();
create trigger set_updated_at before update on public.external_earnings
  for each row execute function private.set_updated_at();

create trigger audit after insert or update or delete on public.platforms
  for each row execute function private.audit_row_change();
create trigger audit after insert or update or delete on public.platform_connections
  for each row execute function private.audit_row_change();
create trigger audit after insert or update or delete on public.opportunities
  for each row execute function private.audit_row_change();
create trigger audit after insert or update or delete on public.external_earnings
  for each row execute function private.audit_row_change();

-- Grants --------------------------------------------------------------------------
revoke all on public.platforms, public.platform_connections, public.sync_runs,
  public.opportunities, public.external_earnings from anon, authenticated;

grant select on public.platforms to authenticated;

-- credentials_ref is deliberately absent from the column grant.
grant select (id, org_id, org_kind, platform_id, external_account_id, external_handle,
  status, last_sync_at, last_sync_status, last_sync_error, created_at, updated_at)
  on public.platform_connections to authenticated;
grant insert (org_id, platform_id, external_handle) on public.platform_connections to authenticated;
grant update (external_handle) on public.platform_connections to authenticated;
grant delete on public.platform_connections to authenticated;

grant select on public.sync_runs to authenticated;

grant select on public.opportunities to authenticated;
grant insert (org_id, source, platform_id, brand_name, title, brief, url, offered_cents,
  currency, stage, due_at, notes) on public.opportunities to authenticated;
grant update (brand_name, title, brief, url, offered_cents, currency, stage, due_at,
  notes, deleted_at) on public.opportunities to authenticated;

grant select on public.external_earnings to authenticated;
grant insert (org_id, opportunity_id, platform_id, brand_name, amount_cents, currency,
  state, expected_pay_date, received_at, notes) on public.external_earnings to authenticated;
grant update (brand_name, amount_cents, currency, state, expected_pay_date, received_at,
  notes, deleted_at) on public.external_earnings to authenticated;

-- RLS ------------------------------------------------------------------------------
alter table public.platforms            enable row level security;
alter table public.platform_connections enable row level security;
alter table public.sync_runs            enable row level security;
alter table public.opportunities        enable row level security;
alter table public.external_earnings    enable row level security;

create policy platforms_select on public.platforms for select to authenticated
  using (true);

create policy platform_connections_select on public.platform_connections for select to authenticated
  using (private.has_org_role(org_id, 'viewer') or private.is_staff());
create policy platform_connections_insert on public.platform_connections for insert to authenticated
  with check (private.has_org_role(org_id, 'member'));
create policy platform_connections_update on public.platform_connections for update to authenticated
  using (private.has_org_role(org_id, 'member'))
  with check (private.has_org_role(org_id, 'member'));
create policy platform_connections_delete on public.platform_connections for delete to authenticated
  using (private.has_org_role(org_id, 'admin'));

create policy sync_runs_select on public.sync_runs for select to authenticated
  using (private.has_org_role(org_id, 'viewer') or private.is_staff());

create policy opportunities_select on public.opportunities for select to authenticated
  using (private.has_org_role(org_id, 'viewer') or private.is_staff());
-- Clients may only create hand-entered rows; synced/email rows come from the server.
create policy opportunities_insert on public.opportunities for insert to authenticated
  with check (private.has_org_role(org_id, 'member') and source in ('manual', 'csv'));
create policy opportunities_update on public.opportunities for update to authenticated
  using (private.has_org_role(org_id, 'member'))
  with check (private.has_org_role(org_id, 'member'));

create policy external_earnings_select on public.external_earnings for select to authenticated
  using (private.has_org_role(org_id, 'viewer') or private.is_staff());
create policy external_earnings_insert on public.external_earnings for insert to authenticated
  with check (private.has_org_role(org_id, 'member'));
create policy external_earnings_update on public.external_earnings for update to authenticated
  using (private.has_org_role(org_id, 'member'))
  with check (private.has_org_role(org_id, 'member'));
