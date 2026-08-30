#!/bin/sh

echo "Čekam bazu podataka..."
while ! nc -z db 5432; do
  sleep 0.5
done
echo "PostgreSQL baza je dostupna!"

# Automatske migracije
python manage.py migrate

# Automatsko ubacivanje početnih podataka ako postoji fajl
if [ -f "/app/initial_data.json" ]; then
    echo "Učitavam početne podatke..."
    python manage.py loaddata initial_data.json
fi

exec "$@"