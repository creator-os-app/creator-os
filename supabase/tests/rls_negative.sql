-- Negative RLS test (T-002 acceptance). Run on a DB where all migrations are
-- applied. Plain PostgreSQL: load tests/supabase_shim.sql BEFORE the
-- migrations. Real Supabase: skip the shim and run this in the SQL editor on a
-- scratch project, not production. Prints PASS/FAIL per check; every FAIL is a
-- hole. Cleans up after itself by rolling back.
begin;

-- Fixtures (as table owner / service role)
insert into auth.users (id, email) values
  ('00000000-0000-0000-0000-00000000000a', 'a@test.local'),
  ('00000000-0000-0000-0000-00000000000b', 'b@test.local'),
  ('00000000-0000-0000-0000-0000000000f0', 'f@test.local');
-- public.users rows are created by the sign-up trigger; promote the founder
-- the way a real operator would (service role / SQL editor: auth.uid() is null).
update public.users set role = 'founder' where id = '00000000-0000-0000-0000-0000000000f0';
insert into public.earnings (id, creator_id, amount_cents, state) values
  ('10000000-0000-0000-0000-00000000000a', '00000000-0000-0000-0000-00000000000a', 5000, 'earned'),
  ('10000000-0000-0000-0000-00000000000b', '00000000-0000-0000-0000-00000000000b', 9000, 'earned');
insert into public.audit_log (actor_kind, action, entity_type) values ('system', 'fixture', 'test');

create or replace function pg_temp.report(name text, ok boolean) returns void
language plpgsql as $$ begin raise notice '% : %', case when ok then 'PASS' else 'FAIL' end, name; end $$;

do $$
declare n int; r public.user_role; failed boolean;
  a constant text := '00000000-0000-0000-0000-00000000000a';
  f constant text := '00000000-0000-0000-0000-0000000000f0';
begin
  -- ===== signed in as creator A =====
  perform set_config('request.jwt.claim.sub', a, true);
  set local role authenticated;

  select count(*) into n from public.earnings;
  perform pg_temp.report('A sees only own earnings (1 row)', n = 1);

  select count(*) into n from public.users;
  perform pg_temp.report('A sees only own user row', n = 1);

  update public.earnings set amount_cents = 1 where creator_id = '00000000-0000-0000-0000-00000000000b';
  get diagnostics n = row_count;
  perform pg_temp.report('A cannot modify B''s earnings', n = 0);

  begin
    insert into public.earnings (creator_id, amount_cents) values ('00000000-0000-0000-0000-00000000000b', 1);
    failed := false;
  exception when others then failed := true; end;
  perform pg_temp.report('A cannot insert earnings for B', failed);

  begin insert into public.audit_log (action, entity_type) values ('x','y'); failed := false;
  exception when others then failed := true; end;
  perform pg_temp.report('A cannot write audit_log', failed);

  select count(*) into n from public.audit_log;
  perform pg_temp.report('A cannot read audit_log', n = 0);

  -- ----- privilege escalation / money integrity -----
  begin update public.users set role = 'founder' where id = a::uuid; get diagnostics n = row_count; failed := (n = 0);
  exception when others then failed := true; end;
  perform pg_temp.report('A cannot promote self to founder', failed);

  -- DESIGN DECISION (see notes): creators may legitimately log manual earnings.
  begin update public.earnings set state = 'received', amount_cents = 99999999
          where creator_id = a::uuid; get diagnostics n = row_count; failed := (n = 0);
  exception when others then failed := true; end;
  perform pg_temp.report('[design decision] A cannot edit own earnings state/amount', failed);

  begin update public.users set status = 'vip', deleted_at = now() where id = a::uuid;
        get diagnostics n = row_count; failed := (n = 0);
  exception when others then failed := true; end;
  perform pg_temp.report('A cannot change own status/deleted_at', failed);

  reset role;

  -- ===== founder F =====
  perform set_config('request.jwt.claim.sub', f, true);
  set local role authenticated;
  select count(*) into n from public.earnings;
  perform pg_temp.report('founder sees all earnings (2 rows)', n = 2);
  select count(*) into n from public.audit_log;
  perform pg_temp.report('founder can read audit_log', n >= 1);
  begin delete from public.audit_log; get diagnostics n = row_count; failed := (n = 0);
  exception when others then failed := true; end;
  perform pg_temp.report('founder cannot delete audit_log rows', failed);
  reset role;

  -- ===== sign-up flow =====
  insert into auth.users (id, email) values ('00000000-0000-0000-0000-0000000000c0', 'new@test.local');
  select count(*) into n from public.users where id = '00000000-0000-0000-0000-0000000000c0';
  perform pg_temp.report('new auth user gets a public.users row (creator)', n = 1);
end $$;

rollback;
