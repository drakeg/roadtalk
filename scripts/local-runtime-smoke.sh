#!/bin/sh
# Read-only verification of a running local Compose stack. No reset or migration.
set -eu
ENV_FILE=${ENV_FILE:-.env}
[ -f "$ENV_FILE" ] || { echo "Missing local environment file" >&2; exit 1; }
compose() {
    docker compose --env-file "$ENV_FILE" "$@"
}
compose exec -T database sh -ec 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 -Atc "SELECT PostGIS_Full_Version()" >/dev/null'
echo "PostGIS query passed"
compose exec -T backend alembic current --check-heads
compose exec -T backend python - <<'PY'
import json
import urllib.request

for path in ("/health/live", "/health/ready"):
    with urllib.request.urlopen("http://127.0.0.1:8000" + path, timeout=5) as response:
        if response.status != 200:
            raise SystemExit("Unhealthy endpoint: " + path)
        json.load(response)
    print(path + " passed")
PY
echo "Local runtime smoke passed (database, migration heads, HTTP health)"
