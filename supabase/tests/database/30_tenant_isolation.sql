-- Regression tests for v1 defect #3 (one creator's synced/private deals
-- visible to everyone) and general cross-tenant isolation.
begin;
create extension if not exists pgtap with schema extensions;
select plan(16);

insert into auth.users (id, email) values
  ('a1111111-1111-4111-8111-111111111111', 'alice@example.com'),
  ('b2222222-2222-4222-8222-222222222222', 'bob@example.com');

create temp table ids (name text primary key, id uuid) on commit drop;
grant select on ids to authenticated;
insert into ids
  select 'alice_org', id from public.organizations where created_by = 'a1111111-1111-4111-8111-111111111111' and is_personal
  union all
  select 'bob_org', id from public.organizations where created_by = 'b2222222-2222-4222-8222-222222222222' and is_personal;

-- Server-side (service) fixtures for Bob: a synced TRYBE deal, a connection
-- with a secret pointer, and tracked earnings.
insert into public.platform_connections (id, org_id, platform_id, external_account_id, status, credentials_ref)
  select gen_random_uuid(), (select id from ids where name = 'bob_org'), p.id, 'bob-trybe', 'connected', 'vault://bob/trybe'
    from public.platforms p where p.slug = 'trybe';
insert into public.opportunities (org_id, source, platform_id, external_id, brand_name, title, raw)
  select (select id from ids where name = 'bob_org'), 'platform', p.id, 'T-1', 'Glow Co', 'Serum UGC', '{"secret":"x"}'
    from public.platforms p where p.slug = 'trybe';
insert into public.external_earnings (org_id, brand_name, amount_cents, state)
  values ((select id from ids where name = 'bob_org'), 'Glow Co', 25000, 'earned');

-- Act as Alice.
select set_config('request.jwt.claims', '{"sub":"a1111111-1111-4111-8111-111111111111","role":"authenticated"}', true);
set local role authenticated;

select is((select count(*)::int from public.opportunities), 0, 'cannot see another creator''s opportunities');
select is((select count(*)::int from public.external_earnings), 0, 'cannot see another creator''s earnings');
select is((select count(*)::int from public.platform_connections), 0, 'cannot see another creator''s connections');
select is((select count(*)::int from public.organizations), 1, 'sees only her own organisation');
select is((select count(*)::int from public.org_members), 1, 'sees only her own memberships');
select is((select count(*)::int from public.profiles), 1, 'sees only her own profile');
select is((select count(*)::int from public.audit_log where org_id = (select id from ids where name = 'bob_org')),
  0, 'cannot read another organisation''s audit trail');

select throws_ok(
  format($$ insert into public.opportunities (org_id, brand_name, title) values (%L, 'X', 'Y') $$,
         (select id from ids where name = 'bob_org')),
  '42501', null, 'cannot create opportunities in another creator''s workspace');

select throws_ok(
  format($$ insert into public.external_earnings (org_id, amount_cents) values (%L, 100) $$,
         (select id from ids where name = 'bob_org')),
  '42501', null, 'cannot record earnings in another creator''s workspace');

select lives_ok(
  $$ update public.opportunities set title = 'hijacked' $$,
  'blind update across tenants runs...');

select throws_ok(
  format($$ insert into public.opportunities (org_id, source, platform_id, external_id, brand_name, title)
            select %L, 'platform', id, 'FAKE', 'X', 'Y' from public.platforms where slug = 'trybe' $$,
         (select id from ids where name = 'alice_org')),
  '42501', null, 'clients cannot forge platform-synced rows, even in their own workspace');

select throws_ok(
  $$ select credentials_ref from public.platform_connections $$,
  '42501', null, 'credentials_ref column is unreadable');

select lives_ok(
  format($$ insert into public.opportunities (org_id, brand_name, title, offered_cents) values (%L, 'Mine', 'Own deal', 5000) $$,
         (select id from ids where name = 'alice_org')),
  'can create a manual opportunity in her own workspace');
select is((select count(*)::int from public.opportunities), 1, 'and sees exactly that one');

reset role;
select is((select title from public.opportunities where external_id = 'T-1'), 'Serum UGC',
  '...but changed nothing in Bob''s workspace');
select is((select created_by from public.opportunities where brand_name = 'Mine'),
  'a1111111-1111-4111-8111-111111111111'::uuid, 'created_by is stamped from the session, not the client');

select * from finish();
rollback;
