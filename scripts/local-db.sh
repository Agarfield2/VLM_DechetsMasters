#!/usr/bin/env bash
# Base PostgreSQL locale SANS Docker (alternative a docker compose).
# Prerequis : PostgreSQL installe (ex. brew install postgresql@16).
# Usage : scripts/local-db.sh start|stop|reset|psql
set -euo pipefail
# Evite "le postmaster est devenu multithreade" sous macOS (locale invalide)
export LC_ALL=en_US.UTF-8

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PGDATA="$ROOT/.local/pgdata"
PORT="${POSTGRES_PORT:-5433}"
DB="${POSTGRES_DB:-dechetsmasters}"
USER_NAME="${POSTGRES_USER:-dechets}"
PASS="${POSTGRES_PASSWORD:-dechets_dev}"

for d in /opt/homebrew/opt/postgresql@16/bin /opt/homebrew/opt/postgresql@17/bin /usr/lib/postgresql/16/bin; do
  [ -d "$d" ] && PATH="$d:$PATH"
done

# Charge schema + seed + comptes de demo dans la base de dev et dans la base de test (<base>_test)
load_sql() {
  for target in "$DB" "${DB}_test"; do
    PGPASSWORD="$PASS" psql -h localhost -p "$PORT" -U "$USER_NAME" -d postgres -tc \
      "SELECT 1 FROM pg_database WHERE datname='$target'" | grep -q 1 \
      || PGPASSWORD="$PASS" createdb -h localhost -p "$PORT" -U "$USER_NAME" "$target"
    PGPASSWORD="$PASS" psql -q -h localhost -p "$PORT" -U "$USER_NAME" -d "$target" -v ON_ERROR_STOP=1 \
      -f "$ROOT/db/schema.sql" -f "$ROOT/db/seed.sql" -f "$ROOT/db/demo_users.sql" >/dev/null
  done
}

case "${1:-}" in
  start)
    if [ ! -d "$PGDATA" ]; then
      mkdir -p "$PGDATA"
      printf '%s' "$PASS" > "$ROOT/.local/pwfile"
      initdb -D "$PGDATA" -U "$USER_NAME" --pwfile="$ROOT/.local/pwfile" --auth=scram-sha-256 -E UTF8 >/dev/null
    fi
    pg_ctl -D "$PGDATA" -o "-p $PORT -k /tmp" -l "$ROOT/.local/pg.log" -w start
    PGPASSWORD="$PASS" psql -h localhost -p "$PORT" -U "$USER_NAME" -d postgres -tc \
      "SELECT 1 FROM pg_database WHERE datname='$DB'" | grep -q 1 \
      || PGPASSWORD="$PASS" createdb -h localhost -p "$PORT" -U "$USER_NAME" "$DB"
    load_sql
    echo "Base prete : postgres://$USER_NAME:***@localhost:$PORT/$DB"
    ;;
  stop)  pg_ctl -D "$PGDATA" stop ;;
  reset) pg_ctl -D "$PGDATA" stop 2>/dev/null || true; rm -rf "$ROOT/.local"; "$0" start ;;
  psql)  PGPASSWORD="$PASS" psql -h localhost -p "$PORT" -U "$USER_NAME" -d "$DB" ;;
  *) echo "Usage: $0 start|stop|reset|psql"; exit 1 ;;
esac
