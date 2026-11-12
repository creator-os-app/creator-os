-- Structural guards. These fail when someone adds a table or function
-- without the security scaffolding every object must have.
begin;
create extension if not exists pgtap with schema extensions;
select plan(9);

select is(
  (select array_agg(c.relname order by c.relname)
     from pg_class c join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public' and c.relkind = 'r' and not c.relrowsecurity),
  null,
  'every public table has row-level security enabled'
);

select is(
  (select array_agg(distinct table_name::text order by table_name::text)
     from information_schema.role_table_grants
    where grantee = 'anon' and table_schema = 'public'),
  null,
  'anon (signed-out) has no privileges on any public table'
);

-- Allowlists: adding a client-writable table must be a deliberate, reviewed
-- change to this test.
select is(
  (select array_agg(c.relname::text order by c.relname)
     from pg_class c join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public' and c.relkind = 'r'
      and has_table_privilege('authenticated', c.oid, 'INSERT')),
  null,
  'authenticated has no table-wide INSERT grant anywhere (column grants only)'
);

select is(
  (select array_agg(distinct table_name::text order by table_name::text)
     from information_schema.column_privileges
    where grantee = 'authenticated' and table_schema = 'public' and privilege_type = 'INSERT'),
  array['creator_social_accounts', 'external_earnings', 'opportunities', 'platform_connections'],
  'authenticated may insert only into the four creator-owned tables'
);

select is(
  (select array_agg(c.relname::text order by c.relname)
     from pg_class c join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public' and c.relkind = 'r'
      and has_table_privilege('authenticated', c.oid, 'DELETE')),
  array['creator_social_accounts', 'platform_connections'],
  'authenticated may delete only social accounts and platform connections'
);

select is(
  (select array_agg(c.relname::text order by c.relname)
     from pg_class c join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public' and c.relkind = 'r'
      and (has_table_privilege('authenticated', c.oid, 'TRUNCATE')
           or has_table_privilege('authenticated', c.oid, 'REFERENCES')
           or has_table_privilege('authenticated', c.oid, 'TRIGGER'))),
  null,
  'authenticated has no TRUNCATE/REFERENCES/TRIGGER on any table'
);

select ok(
  not has_column_privilege('authenticated', 'public.platform_connections', 'credentials_ref', 'SELECT'),
  'platform_connections.credentials_ref is not readable by clients'
);

select is(
  (select array_agg(p.proname::text order by p.proname)
     from pg_proc p join pg_namespace n on n.oid = p.pronamespace
    where n.nspname in ('public', 'private') and p.prosecdef
      and not exists (select 1 from unnest(coalesce(p.proconfig, '{}')) c where c like 'search_path=%')),
  null,
  'every SECURITY DEFINER function pins search_path'
);

select is(
  (select array_agg(p.proname::text order by p.proname)
     from pg_proc p join pg_namespace n on n.oid = p.pronamespace
    where n.nspname = 'public'
      and has_function_privilege('anon', p.oid, 'EXECUTE')),
  null,
  'anon cannot execute any public function'
);

select * from finish();
rollback;
