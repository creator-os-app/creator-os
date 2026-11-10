-- Creator OS — schema v1, migration 2 of 3: core tables.
--
-- Conventions (DATABASE_SCHEMA.md, revised for D-017 on 2026-11-10):
--   * every table has id (uuid), created_at, updated_at unless noted
--   * money is integer cents + currency code, never floats
--   * soft-delete via deleted_at on business records; audit_log is append-only
--   * connector-synced entities (campaigns, submissions, earnings, messages)
--     carry (platform_id, external_id) + sync_state + last_synced_at, and the
--     platform-specific payload lives in `raw` (jsonb). No platform-specific
--     columns exist on core tables.

-- ---------------------------------------------------------------------------
-- Platform registry (D-017). TRYBE is connector #1, not the data model.
-- ---------------------------------------------------------------------------
create table public.platforms (
  id          uuid primary key default gen_random_uuid(),
  slug        text not null unique,
  name        text not null,
  kind        public.platform_kind not null default 'other',
  website_url text,
  is_active   boolean not null default true,
  metadata    jsonb not null default '{}'::jsonb,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

insert into public.platforms (slug, name, kind, website_url) values
  ('trybe',      'TRYBE',              'marketplace', 'https://jointrybe.com'),
  ('aspire',     'Aspire',             'marketplace', 'https://creators.aspireiq.com'),
  ('joinbrands', 'Join Brands',        'marketplace', 'https://joinbrands.com'),
  ('insense',    'Insense',            'marketplace', 'https://insense.pro'),
  ('collabstr',  'Collabstr',          'marketplace', 'https://collabstr.com'),
  ('direct',     'Direct / Email',     'email',       null),
  ('instagram',  'Instagram',          'social',      'https://www.instagram.com'),
  ('tiktok',     'TikTok',             'social',      'https://www.tiktok.com'),
  ('stripe',     'Stripe',             'payments',    'https://stripe.com'),
  ('manual',     'Manual entry',       'manual',      null)
on conflict (slug) do nothing;

-- ---------------------------------------------------------------------------
-- Identity and access. public.users.id mirrors auth.users.id (Supabase Auth).
-- ---------------------------------------------------------------------------
create table public.users (
  id            uuid primary key references auth.users (id) on delete cascade,
  email         text not null,
  role          public.user_role not null default 'creator',
  status        text not null default 'active',
  last_login_at timestamptz,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now(),
  deleted_at    timestamptz
);
create unique index users_email_lower_idx on public.users (lower(email));

create table public.creator_profiles (
  id              uuid primary key default gen_random_uuid(),
  user_id         uuid not null unique references public.users (id) on delete cascade,
  display_name    text,
  niches          text[] not null default '{}',
  socials         jsonb not null default '[]'::jsonb,
  base_rates      jsonb not null default '{}'::jsonb,
  timezone        text not null default 'UTC',
  portfolio_links text[] not null default '{}',
  onboarding_state text not null default 'invited',
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now(),
  deleted_at      timestamptz
);

create table public.brand_profiles (
  id              uuid primary key default gen_random_uuid(),
  user_id         uuid not null unique references public.users (id) on delete cascade,
  company_name    text,
  website         text,
  industry        text,
  billing_contact jsonb not null default '{}'::jsonb,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now(),
  deleted_at      timestamptz
);

-- Founder access is a role, not a row here; this table scopes delegated staff.
create table public.team_members (
  id              uuid primary key default gen_random_uuid(),
  user_id         uuid not null unique references public.users (id) on delete cascade,
  permission_scope jsonb not null default '{}'::jsonb,
  granted_by      uuid references public.users (id),
  revoked_at      timestamptz,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- Platform connections: one row per creator account link on a platform.
-- credentials_ref is a POINTER to the vault/secret store. Secrets themselves
-- are never stored in this database (SECURITY_AND_OWNERSHIP.md).
-- ---------------------------------------------------------------------------
create table public.platform_connections (
  id                  uuid primary key default gen_random_uuid(),
  creator_id          uuid not null references public.users (id) on delete cascade,
  platform_id         uuid not null references public.platforms (id),
  external_account_id text,
  external_handle     text,
  status              public.connection_status not null default 'not_connected',
  credentials_ref     text,
  last_sync_at        timestamptz,
  last_sync_status    public.sync_status not null default 'never',
  last_sync_error     text,
  metadata            jsonb not null default '{}'::jsonb,
  created_at          timestamptz not null default now(),
  updated_at          timestamptz not null default now(),
  deleted_at          timestamptz,
  unique (creator_id, platform_id, external_account_id)
);
create index platform_connections_creator_idx
  on public.platform_connections (creator_id, platform_id);

-- ---------------------------------------------------------------------------
-- Marketplace core. brand_user_id is set when the brand has an on-platform
-- account; brand_name always carries the display name so connector-synced
-- campaigns work before the brand ever joins Creator OS.
-- ---------------------------------------------------------------------------
create table public.campaigns (
  id                    uuid primary key default gen_random_uuid(),
  brand_user_id         uuid references public.users (id),
  brand_name            text,
  platform_id           uuid references public.platforms (id),
  external_id           text,
  platform_connection_id uuid references public.platform_connections (id),
  title                 text not null,
  category              text,
  brief_text            text,
  brief                 jsonb not null default '{}'::jsonb,
  pay_model             public.pay_model,
  rate_cents            integer,
  currency              char(3) not null default 'USD',
  deliverables_count    integer,
  deadline_at           timestamptz,
  status                public.campaign_status not null default 'draft',
  exclusivity_terms     text,
  usage_terms           text,
  sync_state            public.sync_status not null default 'never',
  last_synced_at        timestamptz,
  raw                   jsonb not null default '{}'::jsonb,
  created_by            uuid references public.users (id),
  created_at            timestamptz not null default now(),
  updated_at            timestamptz not null default now(),
  deleted_at            timestamptz
);
create unique index campaigns_platform_external_idx
  on public.campaigns (platform_id, external_id)
  where external_id is not null;

create table public.applications (
  id                  uuid primary key default gen_random_uuid(),
  campaign_id         uuid not null references public.campaigns (id) on delete cascade,
  creator_id          uuid not null references public.users (id) on delete cascade,
  pitch               text,
  proposed_rate_cents integer,
  currency            char(3) not null default 'USD',
  status              public.application_status not null default 'requested',
  decided_at          timestamptz,
  decision_reason     text,
  created_at          timestamptz not null default now(),
  updated_at          timestamptz not null default now(),
  deleted_at          timestamptz,
  unique (campaign_id, creator_id)
);

-- Off-platform deals tracked in the same pipeline (M1 feature). Usually
-- platform_id points at 'direct' or 'manual' in the registry.
create table public.deals (
  id            uuid primary key default gen_random_uuid(),
  creator_id    uuid not null references public.users (id) on delete cascade,
  platform_id   uuid references public.platforms (id),
  external_id   text,
  brand_name    text not null,
  contact       jsonb not null default '{}'::jsonb,
  terms_summary text,
  status        text not null default 'active',
  raw           jsonb not null default '{}'::jsonb,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now(),
  deleted_at    timestamptz
);

create table public.assignments (
  id                uuid primary key default gen_random_uuid(),
  campaign_id       uuid references public.campaigns (id) on delete cascade,
  deal_id           uuid references public.deals (id) on delete cascade,
  creator_id        uuid not null references public.users (id) on delete cascade,
  deliverable_index integer not null default 1,
  due_at            timestamptz,
  status            public.assignment_status not null default 'assigned',
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now(),
  deleted_at        timestamptz,
  constraint assignments_exactly_one_source
    check ((campaign_id is not null) <> (deal_id is not null))
);
create index assignments_creator_idx on public.assignments (creator_id, status);

-- ---------------------------------------------------------------------------
-- Content production
-- ---------------------------------------------------------------------------
create table public.scripts (
  id                  uuid primary key default gen_random_uuid(),
  assignment_id       uuid not null references public.assignments (id) on delete cascade,
  kind                public.script_kind not null,
  body                text not null,
  model_used          text,
  version             integer not null default 1,
  approved_by_creator boolean not null default false,
  created_by          uuid references public.users (id),
  created_at          timestamptz not null default now(),
  updated_at          timestamptz not null default now(),
  deleted_at          timestamptz
);

create table public.media_assets (
  id               uuid primary key default gen_random_uuid(),
  owner_creator_id uuid not null references public.users (id) on delete cascade,
  kind             public.media_kind not null,
  storage_key      text not null,
  duration_seconds numeric,
  width            integer,
  height           integer,
  -- pix_fmt, color transfer etc. — the engine's HDR check reads this.
  color_metadata   jsonb not null default '{}'::jsonb,
  checksum         text,
  -- Originals are immutable and never overwritten (product requirement).
  is_original      boolean not null default false,
  created_at       timestamptz not null default now(),
  updated_at       timestamptz not null default now(),
  deleted_at       timestamptz
);

create table public.edit_projects (
  id            uuid primary key default gen_random_uuid(),
  assignment_id uuid not null references public.assignments (id) on delete cascade,
  creator_id    uuid not null references public.users (id) on delete cascade,
  -- Nondestructive edit decision list: segments, trims, caption spans,
  -- overlays, zooms.
  edl           jsonb not null default '{}'::jsonb,
  engine_version text,
  status        text not null default 'draft',
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now(),
  deleted_at    timestamptz
);

create table public.edit_jobs (
  id              uuid primary key default gen_random_uuid(),
  edit_project_id uuid not null references public.edit_projects (id) on delete cascade,
  stage           public.edit_stage not null,
  status          text not null default 'queued',
  worker          text,
  started_at      timestamptz,
  finished_at     timestamptz,
  error_detail    text,
  qc_report       jsonb not null default '{}'::jsonb,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now()
);

-- assignment_id is nullable on purpose: a connector sync can land a
-- submission before it is matched to an internal assignment (D-017).
create table public.submissions (
  id                     uuid primary key default gen_random_uuid(),
  assignment_id          uuid references public.assignments (id) on delete set null,
  media_asset_id         uuid references public.media_assets (id),
  creator_id             uuid not null references public.users (id) on delete cascade,
  platform_id            uuid references public.platforms (id),
  external_id            text,
  platform_connection_id uuid references public.platform_connections (id),
  submitted_at           timestamptz,
  status                 public.submission_status not null default 'pending',
  sync_state             public.sync_status not null default 'never',
  last_synced_at         timestamptz,
  raw                    jsonb not null default '{}'::jsonb,
  created_at             timestamptz not null default now(),
  updated_at             timestamptz not null default now(),
  deleted_at             timestamptz
);
create unique index submissions_platform_external_idx
  on public.submissions (platform_id, external_id)
  where external_id is not null;
create index submissions_creator_idx on public.submissions (creator_id, status);

create table public.revisions (
  id                        uuid primary key default gen_random_uuid(),
  submission_id             uuid not null references public.submissions (id) on delete cascade,
  requested_by              uuid references public.users (id),
  notes                     text,
  points                    jsonb not null default '[]'::jsonb,
  status                    text not null default 'open',
  resolved_in_submission_id uuid references public.submissions (id),
  created_at                timestamptz not null default now(),
  updated_at                timestamptz not null default now(),
  deleted_at                timestamptz
);

-- ---------------------------------------------------------------------------
-- Money. A row changes state; states are never summed together in any view.
-- ---------------------------------------------------------------------------
create table public.earnings (
  id              uuid primary key default gen_random_uuid(),
  creator_id      uuid not null references public.users (id) on delete cascade,
  assignment_id   uuid references public.assignments (id) on delete set null,
  submission_id   uuid references public.submissions (id) on delete set null,
  campaign_id     uuid references public.campaigns (id) on delete set null,
  platform_id     uuid references public.platforms (id),
  external_id     text,
  brand_name      text,
  amount_cents    integer not null,
  currency        char(3) not null default 'USD',
  basis           public.earning_basis,
  state           public.earning_state not null default 'potential',
  approved_at     timestamptz,
  expected_pay_date date,
  received_at     timestamptz,
  raw             jsonb not null default '{}'::jsonb,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now(),
  deleted_at      timestamptz
);
create unique index earnings_platform_external_idx
  on public.earnings (platform_id, external_id)
  where external_id is not null;
create index earnings_creator_state_idx on public.earnings (creator_id, state);

-- 'received' requires a payments row or the creator's own confirmation.
create table public.payments (
  id                uuid primary key default gen_random_uuid(),
  earning_id        uuid not null references public.earnings (id) on delete cascade,
  processor         text not null default 'manual', -- stripe | manual | platform
  external_reference text,
  paid_at           timestamptz,
  fee_cents         integer not null default 0,
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now()
);

-- Later stage (T-018). The company never stores bank details.
create table public.payout_accounts (
  id                 uuid primary key default gen_random_uuid(),
  creator_id         uuid not null references public.users (id) on delete cascade,
  processor          text not null default 'stripe',
  external_account_id text,
  onboarding_state   text not null default 'not_started',
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- Messages. Outbound rows drafted by an agent stay unsent until approved
-- (requires_approval / approved_by) — approval-before-send is a product rule.
-- ---------------------------------------------------------------------------
create table public.messages (
  id                     uuid primary key default gen_random_uuid(),
  creator_id             uuid not null references public.users (id) on delete cascade,
  platform_id            uuid references public.platforms (id),
  external_id            text,
  platform_connection_id uuid references public.platform_connections (id),
  campaign_id            uuid references public.campaigns (id) on delete set null,
  submission_id          uuid references public.submissions (id) on delete set null,
  direction              public.message_direction not null,
  counterparty_name      text,
  counterparty_ref       text,
  subject                text,
  body                   text not null,
  sent_at                timestamptz,
  requires_approval      boolean not null default false,
  approved_by            uuid references public.users (id),
  sync_state             public.sync_status not null default 'never',
  raw                    jsonb not null default '{}'::jsonb,
  created_at             timestamptz not null default now(),
  updated_at             timestamptz not null default now(),
  deleted_at             timestamptz
);
create unique index messages_platform_external_idx
  on public.messages (platform_id, external_id)
  where external_id is not null;
create index messages_creator_idx on public.messages (creator_id, created_at desc);

-- ---------------------------------------------------------------------------
-- Platform operations
-- ---------------------------------------------------------------------------
create table public.notifications (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references public.users (id) on delete cascade,
  kind          text not null,
  payload       jsonb not null default '{}'::jsonb,
  scheduled_for timestamptz, -- timezone-aware; the 7 AM filming brief uses this
  read_at       timestamptz,
  created_at    timestamptz not null default now(),
  updated_at    timestamptz not null default now()
);

-- Every AI action is a row here first (T-009 groundwork; full task is T-009).
create table public.agent_jobs (
  id                uuid primary key default gen_random_uuid(),
  owner_user_id     uuid not null references public.users (id) on delete cascade,
  specialist_role   text,
  task              text not null,
  inputs            jsonb not null default '{}'::jsonb,
  status            public.agent_job_status not null default 'queued',
  approval_required boolean not null default false,
  approved_by       uuid references public.users (id),
  result_summary    text,
  entity_type       text,
  entity_id         uuid,
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now()
);

-- Append-only. No updated_at by design. Writes happen server-side
-- (service role); the trigger below blocks UPDATE/DELETE for everyone.
create table public.audit_log (
  id           uuid primary key default gen_random_uuid(),
  actor_user_id uuid references public.users (id),
  actor_kind   text not null default 'user', -- user | agent | system
  action       text not null,
  entity_type  text not null,
  entity_id    uuid,
  before       jsonb,
  after        jsonb,
  metadata     jsonb not null default '{}'::jsonb,
  created_at   timestamptz not null default now()
);
create index audit_log_entity_idx on public.audit_log (entity_type, entity_id, created_at desc);
create index audit_log_actor_idx on public.audit_log (actor_user_id, created_at desc);

create table public.feature_flags (
  id         uuid primary key default gen_random_uuid(),
  key        text not null unique,
  value      jsonb not null default 'false'::jsonb,
  updated_by uuid references public.users (id),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- Helpers: updated_at maintenance + audit append-only guard
-- ---------------------------------------------------------------------------
create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

do $$
declare
  t text;
  tables text[] := array[
    'platforms', 'users', 'creator_profiles', 'brand_profiles', 'team_members',
    'platform_connections', 'campaigns', 'applications', 'deals', 'assignments',
    'scripts', 'media_assets', 'edit_projects', 'edit_jobs', 'submissions',
    'revisions', 'earnings', 'payments', 'payout_accounts', 'messages',
    'notifications', 'agent_jobs', 'feature_flags'
  ];
begin
  foreach t in array tables loop
    execute format(
      'create trigger set_updated_at before update on public.%I
       for each row execute function public.set_updated_at()', t);
  end loop;
end;
$$;

create or replace function public.audit_log_append_only()
returns trigger
language plpgsql
as $$
begin
  raise exception 'audit_log is append-only (no UPDATE or DELETE)';
end;
$$;

create trigger audit_log_no_mutation
  before update or delete on public.audit_log
  for each row execute function public.audit_log_append_only();
