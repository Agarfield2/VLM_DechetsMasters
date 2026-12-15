#!/usr/bin/env bash
# Lance l'API PHP en local (sans Docker) sur http://127.0.0.1:8080, branchee sur la base de scripts/local-db.sh.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export POSTGRES_HOST="${POSTGRES_HOST:-localhost}"
export POSTGRES_PORT="${POSTGRES_PORT:-5433}"
export POSTGRES_DB="${POSTGRES_DB:-dechetsmasters}"
export POSTGRES_USER="${POSTGRES_USER:-dechets}"
export POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-dechets_dev}"
export JWT_SECRET="${JWT_SECRET:-dev-only-secret-change-me-0123456789abcdef}"
export AI_SERVICE_URL="${AI_SERVICE_URL:-http://127.0.0.1:8000}"
exec php -S 127.0.0.1:8080 -t "$ROOT/backend/public" "$ROOT/backend/public/index.php"
