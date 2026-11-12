-- Regression for v1 defect #2 (self-issued money). In v2 the only money a
-- client can write is the creator's own off-platform tracking, inside their
-- own workspace, with states that stay consistent. There is no client write
-- path to platform money (the Milestone 7 ledger will be service-only; the
-- schema guard test enforces the insert allowlist).
begin;
create extension if not exists pgtap with schema extensions;
select plan(6);

insert into auth.users (id, email) values
  ('a1111111-1111-4111-8111-111111111111', 'alice@example.com');
create temp table ids (name text primary key, id uuid) on commit drop;
grant select on ids to authenticated;
insert into ids select 'alice_org', id from public.organizations where created_by = 'a1111111-1111-4111-8111-111111111111';

select set_config('request.jwt.claims', '{"sub":"a1111111-1111-4111-8111-111111111111","role":"authenticated"}', true);
set local role authenticated;

select lives_ok(
  format($$ insert into public.external_earnings (org_id, brand_name, amount_cents, state) values (%L, 'Glow', 15000, 'earned') $$,
         (select id from ids where name = 'alice_org')),
  'creator can track an earning in her own workspace');

select throws_ok(
  format($$ insert into public.external_earnings (org_id, amount_cents, state) values (%L, 100, 'received') $$,
         (select id from ids where name = 'alice_org')),
  '23514', null, '"received" requires a received date');

select throws_ok(
  format($$ insert into public.external_earnings (org_id, amount_cents) values (%L, -100) $$,
         (select id from ids where name = 'alice_org')),
  '23514', null, 'negative amounts are rejected');

select throws_ok(
  format($$ insert into public.external_earnings (org_id, amount_cents, currency) values (%L, 100, 'usd') $$,
         (select id from ids where name = 'alice_org')),
  '23514', null, 'currency must be an ISO code');

select throws_ok(
  $$ update public.external_earnings set created_by = null $$,
  '42501', null, 'provenance columns are not client-writable');

select is((select pg_typeof(amount_cents)::text from public.external_earnings limit 1), 'bigint',
  'money is stored as bigint cents');

select * from finish();
rollback;
