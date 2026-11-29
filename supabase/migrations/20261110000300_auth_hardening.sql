-- Creator OS — schema v1, migration 4 of 4: auth hardening.
-- Found by tests/rls_negative.sql on a real PostgreSQL run:
--   1. any user could UPDATE their own users.role and become founder;
--   2. nothing created the public.users row when someone signed up.

-- 1) Sign-up: mirror auth.users into public.users as a plain 'creator'.
--    The role is NEVER read from client-controlled signup metadata. Founders
--    and admins are promoted deliberately (service role / SQL editor).
create or replace function public.handle_new_auth_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  insert into public.users (id, email, role)
  values (new.id, coalesce(new.email, ''), 'creator')
  on conflict (id) do nothing;
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_auth_user();

-- 2) Protect privileged columns on public.users. The service role / direct DB
--    connections (auth.uid() is null) are trusted; signed-in clients are not.
--    Only a founder can change role; role, status and deleted_at are
--    otherwise frozen for everyone else, including the user themselves.
create or replace function public.users_guard_privileged_columns()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if auth.uid() is null then
    return new;
  end if;
  if new.id is distinct from old.id then
    raise exception 'users.id is immutable';
  end if;
  if (new.role is distinct from old.role)
     and coalesce(public.current_user_role(), 'creator') <> 'founder' then
    raise exception 'only a founder may change a user role';
  end if;
  if (new.status is distinct from old.status or new.deleted_at is distinct from old.deleted_at)
     and not public.is_founder_or_admin() then
    raise exception 'only a founder or admin may change account status';
  end if;
  return new;
end;
$$;

drop trigger if exists users_guard_privileged_columns on public.users;
create trigger users_guard_privileged_columns
  before update on public.users
  for each row execute function public.users_guard_privileged_columns();

-- Helper functions need not be callable by anonymous clients.
revoke execute on function public.current_user_role() from anon;
revoke execute on function public.is_founder_or_admin() from anon;
