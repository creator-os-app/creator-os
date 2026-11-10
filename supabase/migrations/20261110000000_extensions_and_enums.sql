-- Creator OS — schema v1, migration 1 of 3: extensions and enums.
-- Architecture: D-017 (platform-agnostic, connector-first). The core is
-- platform-neutral; external platforms integrate through connectors and are
-- referenced by (platform_id, external_id) pairs, never by platform-specific
-- columns on core tables.

create extension if not exists "pgcrypto";

-- Identity -----------------------------------------------------------------
-- Product roles (PRODUCT_REQUIREMENTS.md / SECURITY_AND_OWNERSHIP.md):
-- creator, brand, founder, admin. "admin" covers founder-delegated platform
-- operations staff; founder is the owner role. Team members are tracked in
-- team_members with a permission scope.
create type public.user_role as enum ('creator', 'brand', 'founder', 'admin');

-- Connector layer ------------------------------------------------------------
create type public.platform_kind as enum (
  'marketplace', 'social', 'email', 'payments', 'manual', 'other'
);

create type public.connection_status as enum (
  'not_connected', 'pending', 'connected', 'error', 'revoked'
);

-- Sync state carried by every connector-synced core entity.
create type public.sync_status as enum ('never', 'in_progress', 'ok', 'error');

-- Marketplace core -----------------------------------------------------------
create type public.campaign_status as enum ('draft', 'open', 'closed', 'archived');

create type public.pay_model as enum (
  'flat_per_video', 'per_submission', 'commission', 'hybrid', 'retainer', 'other'
);

create type public.application_status as enum (
  'requested', 'approved', 'declined', 'withdrawn'
);

create type public.assignment_status as enum (
  'assigned', 'filming', 'submitted', 'revision', 'approved', 'paid'
);

-- Content production ---------------------------------------------------------
create type public.script_kind as enum ('hook', 'script', 'shot_list');

create type public.media_kind as enum ('original', 'render', 'broll', 'image');

create type public.edit_stage as enum (
  'transcribe', 'align', 'propose_edl', 'render', 'qc'
);

create type public.submission_status as enum (
  'draft', 'pending', 'approved', 'revision_requested', 'rejected', 'paid'
);

-- Money (ledger states are schema-level, never blended in views) ------------
create type public.earning_state as enum (
  'potential', 'earned', 'receivable', 'received', 'disputed'
);

create type public.earning_basis as enum (
  'per_approved', 'per_submission', 'commission', 'flat', 'bonus', 'other'
);

-- Messaging and agents -------------------------------------------------------
create type public.message_direction as enum ('inbound', 'outbound');

create type public.agent_job_status as enum (
  'queued', 'running', 'awaiting_approval', 'approved', 'completed', 'failed', 'cancelled'
);
