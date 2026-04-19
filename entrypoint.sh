#!/bin/bash
set -e

echo "Waiting for postgres..."
python - <<'PY'
import os, time
import psycopg2

host = os.environ.get("DB_HOST", "db")
port = int(os.environ.get("DB_PORT", "5432"))
name = os.environ.get("DB_NAME")
user = os.environ.get("DB_USER")
password = os.environ.get("DB_PASSWORD")

for i in range(60):
    try:
        conn = psycopg2.connect(host=host, port=port, dbname=name, user=user, password=password)
        conn.close()
        print("Postgres is ready!")
        break
    except Exception as e:
        print("Postgres not ready yet...", e)
        time.sleep(1)
else:
    raise SystemExit("Postgres not ready after 60s")
PY

echo "Running migrations..."
python manage.py migrate

exec "$@"