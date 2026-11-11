-- Signup provisions a profile, a personal creator workspace and an owner
-- membership atomically; sign-up and sign-in are audited by the database.
begin;
create extension if not exists pgtap with schema extensions;
select plan(9);

insert into auth.users (id, email, raw_user_meta_data) values
  ('a1111111-1111-4111-8111-111111111111', 'alice@example.com', '{"full_name":"Alice Example"}');

select is((select display_name from public.profiles where id = 'a1111111-1111-4111-8111-111111111111'),
  'Alice Example', 'profile created with display name from signup metadata');

select is((select count(*)::int from public.organizations
            where created_by = 'a1111111-1111-4111-8111-111111111111' and is_personal and kind = 'creator'),
  1, 'exactly one personal creator workspace');

select is((select m.role::text from public.org_members m
             join public.organizations o on o.id = m.org_id
            where o.created_by = 'a1111111-1111-4111-8111-111111111111' and o.is_personal),
  'owner', 'user owns their personal workspace');

select is((select count(*)::int from public.creator_profiles cp
             join public.organizations o on o.id = cp.org_id
            where o.created_by = 'a1111111-1111-4111-8111-111111111111'),
  1, 'creator profile row created');

select ok((select slug from public.organizations where created_by = 'a1111111-1111-4111-8111-111111111111')
  ~ '^alice-example-[0-9a-f]{8}$', 'slug derived from name with random suffix');

select is((select count(*)::int from public.audit_log
            where action = 'auth.sign_up' and actor_user_id = 'a1111111-1111-4111-8111-111111111111'),
  1, 'sign-up audited');

update auth.users set last_sign_in_at = now() where id = 'a1111111-1111-4111-8111-111111111111';
select is((select count(*)::int from public.audit_log
            where action = 'auth.sign_in' and actor_user_id = 'a1111111-1111-4111-8111-111111111111'),
  1, 'sign-in audited');

update auth.users set updated_at = now() where id = 'a1111111-1111-4111-8111-111111111111';
select is((select count(*)::int from public.audit_log where action = 'auth.sign_in'),
  1, 'unrelated auth.users updates are not logged as sign-ins');

insert into auth.users (id, email) values ('b2222222-2222-4222-8222-222222222222', null);
select is((select display_name from public.profiles where id = 'b2222222-2222-4222-8222-222222222222'),
  'Creator', 'signup without email or name still provisions');

select * from finish();
rollback;
