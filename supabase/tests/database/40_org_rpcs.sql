-- Organisation lifecycle through the RPCs: create, invite, accept, roles,
-- last-owner protection, personal-workspace rules.
begin;
create extension if not exists pgtap with schema extensions;
select plan(20);

insert into auth.users (id, email) values
  ('a1111111-1111-4111-8111-111111111111', 'alice@example.com'),
  ('b2222222-2222-4222-8222-222222222222', 'bob@example.com'),
  ('c3333333-3333-4333-8333-333333333333', 'carol@example.com');

create temp table ids (name text primary key, id uuid, token text) on commit drop;
grant select, insert, update on ids to authenticated;

-- Bob creates a brand.
select set_config('request.jwt.claims', '{"sub":"b2222222-2222-4222-8222-222222222222","role":"authenticated"}', true);
set local role authenticated;

insert into ids (name, id) values ('brand', public.create_organization('brand', 'Acme Skincare'));
select is((select kind::text from public.organizations where id = (select id from ids where name = 'brand')),
  'brand', 'brand organisation created');
select is((select role::text from public.org_members
            where org_id = (select id from ids where name = 'brand') and user_id = 'b2222222-2222-4222-8222-222222222222'),
  'owner', 'creator of an organisation is its owner');
select is((select count(*)::int from public.brand_profiles where org_id = (select id from ids where name = 'brand')),
  1, 'brand profile row created');

select throws_ok(
  format($$ select public.create_org_invitation(%L, 'alice@example.com', 'owner') $$, (select id from ids where name = 'brand')),
  '22023', null, 'cannot invite directly as owner');

insert into ids (name, token) values ('invite',
  public.create_org_invitation((select id from ids where name = 'brand'), 'Alice@Example.com', 'member'));
select ok((select length(token) = 64 from ids where name = 'invite'), 'invitation returns a 64-char token');
select is((select count(*)::int from public.org_invitations), 1, 'admin sees the pending invitation');

select throws_ok(
  format($$ select public.create_org_invitation(%L, 'x@example.com', 'member') $$,
         (select id from public.organizations where is_personal)),
  '42501', null, 'personal workspaces cannot invite members');

-- Carol has the link but is not the invitee.
select set_config('request.jwt.claims', '{"sub":"c3333333-3333-4333-8333-333333333333","role":"authenticated"}', true);
select throws_ok(
  format($$ select public.accept_org_invitation(%L) $$, (select token from ids where name = 'invite')),
  '42501', null, 'an invitation cannot be used by a different account');

-- Alice accepts.
select set_config('request.jwt.claims', '{"sub":"a1111111-1111-4111-8111-111111111111","role":"authenticated"}', true);
select is(public.accept_org_invitation((select token from ids where name = 'invite')),
  (select id from ids where name = 'brand'), 'invitee accepts and joins');
select throws_ok(
  format($$ select public.accept_org_invitation(%L) $$, (select token from ids where name = 'invite')),
  '22023', null, 'tokens are single-use');

update public.brand_profiles set industry = 'Beauty' where org_id = (select id from ids where name = 'brand');
select is((select industry from public.brand_profiles where org_id = (select id from ids where name = 'brand')),
  'Beauty', 'a member can edit the brand profile');

select throws_ok(
  format($$ select public.create_org_invitation(%L, 'dan@example.com', 'member') $$, (select id from ids where name = 'brand')),
  '42501', null, 'a member cannot invite');
select is((select count(*)::int from public.org_invitations), 0, 'a member cannot see invitations');

-- Bob makes Alice admin; Alice still cannot take ownership.
select set_config('request.jwt.claims', '{"sub":"b2222222-2222-4222-8222-222222222222","role":"authenticated"}', true);
select lives_ok(
  format($$ select public.set_org_member_role(%L, 'a1111111-1111-4111-8111-111111111111', 'admin') $$, (select id from ids where name = 'brand')),
  'owner promotes member to admin');
select throws_ok(
  format($$ select public.remove_org_member(%L, 'b2222222-2222-4222-8222-222222222222') $$, (select id from ids where name = 'brand')),
  '23514', null, 'the last owner cannot leave');
select throws_ok(
  format($$ select public.set_org_member_role(%L, 'b2222222-2222-4222-8222-222222222222', 'admin') $$, (select id from ids where name = 'brand')),
  '23514', null, 'the last owner cannot demote themselves');

select set_config('request.jwt.claims', '{"sub":"a1111111-1111-4111-8111-111111111111","role":"authenticated"}', true);
select throws_ok(
  format($$ select public.set_org_member_role(%L, 'a1111111-1111-4111-8111-111111111111', 'owner') $$, (select id from ids where name = 'brand')),
  '42501', null, 'an admin cannot grant ownership');
select throws_ok(
  format($$ select public.remove_org_member(%L, 'b2222222-2222-4222-8222-222222222222') $$, (select id from ids where name = 'brand')),
  '42501', null, 'an admin cannot remove an owner');
select ok((select count(*) > 0 from public.audit_log where org_id = (select id from ids where name = 'brand')),
  'an admin can read the organisation''s audit trail');

select throws_ok(
  format($$ select public.remove_org_member(%L, 'a1111111-1111-4111-8111-111111111111') $$,
         (select id from public.organizations where is_personal and created_by = 'a1111111-1111-4111-8111-111111111111')),
  '42501', null, 'nobody can leave their personal workspace');

select * from finish();
rollback;
