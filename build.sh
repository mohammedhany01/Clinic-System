#!/usr/bin/env bash
# Render build step: install, collect static files, migrate, create the admin user once.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input

# Creates the admin user from DJANGO_SUPERUSER_* env vars. Safe to re-run.
python manage.py createsuperuser --no-input || true
