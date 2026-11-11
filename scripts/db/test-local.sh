#!/usr/bin/env bash
# Run the database test suite without Docker.
#
# Creates a throwaway database on an existing PostgreSQL server (15+ with the
# pgTAP extension and pg_prove installed), loads the Supabase shim, applies
# every migration in order, runs supabase/tests with pg_prove, then drops the
# database.
#
# Preferred path when Docker is available:  pnpm db:start && pnpm db:test
#
# Connection: standard libpq env vars (PGHOST, PGPORT, PGUSER, PGPASSWORD).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DB="creator_os_test_$$"

cleanup() { dropdb --if-exists "$DB" >/dev/null 2>&1 || true; }
trap cleanup EXIT

createdb "$DB"
psql -q -v ON_ERROR_STOP=1 -d "$DB" -f "$ROOT/scripts/db/supabase-shim.sql" >/dev/null
for f in "$ROOT"/supabase/migrations/*.sql; do
  psql -q -v ON_ERROR_STOP=1 -d "$DB" -f "$f" >/dev/null
  echo "applied $(basename "$f")"
done
pg_prove -d "$DB" --ext .sql -r "$ROOT/supabase/tests"
