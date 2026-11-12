-- Regression tests for v1 defects #1 (self-promotion to founder) and #4
-- (self-approval / self-granted access). Every attempt must fail.
begin;
create extension if not exists pgtap with schema extensions;
select plan(12);

insert into auth.users (id, email) values
  ('a1111111-1111-4111-8111-111111111111', 'alice@example.com'),
  ('b2222222-2222-4222-8222-222222222222', 'bob@example.com');

-- Bob owns a brand; Alice is a plain member of it.
create temp table ids (name text primary key, id uuid) on commit drop;
grant select on ids to authenticated;
insert into ids values ('brand', gen_random_uuid());
insert into public.organizations (id, kind, name, slug, created_by)
  values ((select id from ids where name = 'brand'), 'brand', 'Acme', 'acme', 'b2222222-2222-4222-8222-222222222222');
insert into public.org_members (org_id, user_id, role) values
  ((select id from ids where name = 'brand'), 'b2222222-2222-4222-8222-222222222222', 'owner'),
  ((select id from ids where name = 'brand'), 'a1111111-1111-4111-8111-111111111111', 'member');

-- Act as Alice.
select set_config('request.jwt.claims', '{"sub":"a1111111-1111-4111-8111-111111111111","role":"authenticated"}', true);
set local role authenticated;

select throws_ok(
  $$ insert into public.staff_members (user_id, role) values ('a1111111-1111-4111-8111-111111111111', 'founder') $$,
  '42501', null, 'cannot make yourself platform staff');

select throws_ok(
  $$ update public.staff_members set role = 'founder' $$,
  '42501', null, 'cannot edit staff grants');

select throws_ok(
  $$ update public.org_members set role = 'owner' where user_id = 'a1111111-1111-4111-8111-111111111111' $$,
  '42501', null, 'cannot edit your own org role directly');

select throws_ok(
  $$ insert into public.org_members (org_id, user_id, role)
     select id, 'a1111111-1111-4111-8111-111111111111', 'owner' from public.organizations limit 1 $$,
  '42501', null, 'cannot add yourself to an organisation directly');

select throws_ok(
  $$ insert into public.organizations (kind, name, slug) values ('internal', 'Fake HQ', 'fake-hq') $$,
  '42501', null, 'cannot create organisations directly');

select throws_ok(
  format($$ select public.set_org_member_role(%L, 'a1111111-1111-4111-8111-111111111111', 'owner') $$,
         (select id from ids where name = 'brand')),
  '42501', null, 'a member cannot promote themselves via RPC');

select throws_ok(
  $$ select public.create_organization('internal', 'Fake HQ') $$,
  '42501', null, 'cannot create an internal (staff) organisation');

select throws_ok(
  $$ update public.organizations set kind = 'internal' $$,
  '42501', null, 'cannot change an organisation''s kind');

select throws_ok(
  $$ update public.organizations set is_personal = false $$,
  '42501', null, 'cannot change workspace flags');

select is((select count(*)::int from public.staff_members), 0, 'still sees no staff rows');
select ok(not private.is_staff(), 'still not staff');

reset role;
select is(
  (select role::text from public.org_members
    where user_id = 'a1111111-1111-4111-8111-111111111111' and org_id = (select id from ids where name = 'brand')),
  'member', 'membership unchanged after all attempts');

select * from finish();
rollback;
