#!/usr/bin/env bash
# Start (or reuse) a throwaway PostgreSQL 16 for the integration tests (QA-002).
#
# It listens on 127.0.0.1 only, holds the two roles of the portal (qapro_owner, qapro_app) and
# the database qapro_test owned by qapro_owner. The random password goes into .test-db.env
# (mode 600, ignored by git), which `make check-db` reads. Nothing here is a real credential.
#
#   tools/test-db.sh          start or reuse
#   tools/test-db.sh --stop   remove the container
set -euo pipefail

NAME=qapro-test-db
PORT=${QAPRO_TEST_DB_PORT:-55432}
IMAGE=postgres:16
ROOT=$(cd "$(dirname "$0")/.." && pwd)
ENV_FILE="$ROOT/.test-db.env"

if [[ "${1:-}" == "--stop" ]]; then
    docker rm -f "$NAME" >/dev/null 2>&1 || true
    rm -f "$ENV_FILE"
    echo "removed $NAME"
    exit 0
fi

if docker ps --format '{{.Names}}' | grep -qx "$NAME" && [[ -s "$ENV_FILE" ]]; then
    echo "$NAME is running; $ENV_FILE is in place"
    exit 0
fi

docker rm -f "$NAME" >/dev/null 2>&1 || true
umask 077
PW=$(head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24)
docker run -d --name "$NAME" -p "127.0.0.1:${PORT}:5432" \
    -e POSTGRES_PASSWORD="$PW" -e POSTGRES_INITDB_ARGS="--auth-local=trust" \
    "$IMAGE" >/dev/null

for _ in $(seq 1 60); do
    docker exec "$NAME" pg_isready -U postgres -q && break
    sleep 1
done
sleep 1

docker exec -i "$NAME" psql -q -v ON_ERROR_STOP=1 -U postgres -v pw="$PW" <<'SQL'
CREATE ROLE qapro_owner LOGIN PASSWORD :'pw';
CREATE ROLE qapro_app LOGIN PASSWORD :'pw';
CREATE DATABASE qapro_test OWNER qapro_owner;
REVOKE ALL ON DATABASE qapro_test FROM PUBLIC;
GRANT CONNECT ON DATABASE qapro_test TO qapro_app;
\c qapro_test
REVOKE ALL ON SCHEMA public FROM PUBLIC;
SQL

printf 'QAPRO_TEST_DATABASE_URL=postgresql://qapro_owner:%s@127.0.0.1:%s/qapro_test\n' "$PW" "$PORT" > "$ENV_FILE"
echo "$NAME started on 127.0.0.1:$PORT; $ENV_FILE written"
