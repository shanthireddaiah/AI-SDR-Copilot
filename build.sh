#!/usr/bin/env bash
# Exit immediately if a command exits with a non-zero status
set -o errexit

if [ -d "backend" ]; then
  cd backend
fi

echo "===> Installing Python dependencies..."
pip install -r requirements.txt

echo "===> Collecting static files..."
python manage.py collectstatic --noinput

echo "===> Running database migrations..."
python manage.py migrate --noinput

echo "===> Ensuring admin user exists..."
python init_admin.py

echo "===> Build completed successfully!"
