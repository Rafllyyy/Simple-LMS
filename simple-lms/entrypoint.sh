#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."
until python -c "
import psycopg2, os, sys
try:
    psycopg2.connect(
        host=os.environ.get('POSTGRES_HOST','db'),
        port=os.environ.get('POSTGRES_PORT','5432'),
        dbname=os.environ.get('POSTGRES_DB','simple_lms'),
        user=os.environ.get('POSTGRES_USER','simple_user'),
        password=os.environ.get('POSTGRES_PASSWORD','simple_password')
    )
    print('PostgreSQL ready!')
except Exception as e:
    print(f'Waiting... {e}')
    sys.exit(1)
" 2>/dev/null; do
    sleep 1
done

echo "Running migrations..."
python manage.py migrate --noinput

echo "Starting Django server..."
exec "$@"
