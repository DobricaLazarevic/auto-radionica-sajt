#!/bin/sh

echo "Čekam bazu podataka..."
while ! nc -z db 5432; do
  sleep 0.5
done
echo "PostgreSQL baza je dostupna!"

# Automatska primena migracija
python manage.py migrate

# Pokretanje aplikacije
exec "$@"