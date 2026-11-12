-- Regression for v1 defect #6 (users could not be deleted) and the
-- append-only guarantee of the audit log.
begin;
create extension if not exists pgtap with schema extensions;
select plan(9);

insert into auth.users (id, email) values
  ('a1111111-1111-4111-8111-111111111111', 'alice@example.com'),
  ('b2222222-2222-4222-8222-222222222222', 'bob@example.com');

create temp table ids (name text primary key, id uuid) on commit drop;
insert into ids select 'alice_org', id from public.organizations where created_by = 'a1111111-1111-4111-8111-111111111111';
insert into ids values ('brand', gen_random_uuid());
insert into public.organizations (id, kind, name, slug, created_by)
  values ((select id from ids where name = 'brand'), 'brand', 'Acme', 'acme', 'b2222222-2222-4222-8222-222222222222');
insert into public.org_members (org_id, user_id, role) values
  ((select id from ids where name = 'brand'), 'b2222222-2222-4222-8222-222222222222', 'owner'),
  ((select id from ids where name = 'brand'), 'a1111111-1111-4111-8111-111111111111', 'member');
insert into public.opportunities (org_id, brand_name, title)
  values ((select id from ids where name = 'alice_org'), 'Glow', 'Deal');

select lives_ok(
  $$ delete from auth.users where id = 'a1111111-1111-4111-8111-111111111111' $$,
  'a user with audit history can be deleted');
select is((select count(*)::int from public.organizations where id = (select id from ids where name = 'alice_org')),
  0, 'their personal workspace is erased');
select is((select count(*)::int from public.opportunities), 0, 'and its data with it');
select is((select count(*)::int from public.organizations where id = (select id from ids where name = 'brand')),
  1, 'shared organisations remain');
select is((select count(*)::int from public.org_members where user_id = 'a1111111-1111-4111-8111-111111111111'),
  0, 'memberships are removed');
select ok((select count(*) > 0 from public.audit_log where actor_user_id = 'a1111111-1111-4111-8111-111111111111'),
  'audit history is retained (pseudonymous id only)');

select throws_ok($$ update public.audit_log set action = 'tampered' $$, '42501', null,
  'audit_log rejects UPDATE, even for the owner');
select throws_ok($$ delete from public.audit_log $$, '42501', null,
  'audit_log rejects DELETE, even for the owner');
select throws_ok($$ truncate public.audit_log $$, '42501', null,
  'audit_log rejects TRUNCATE');

select * from finish();
rollback;
