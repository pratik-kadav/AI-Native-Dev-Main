#!/bin/bash

# Reboot Database: Drop all tables, re-run migrations, and seed
# Usage: ./reboot_db.sh

echo "Rebooting and seeding database..."

# Ensure the virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Drop all tables in the public schema
echo "Dropping all tables in public schema..."
psql -d appointment_db -h /var/run/postgresql -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"

# Apply all migrations
echo "Upgrading database schema..."
python3 -m flask db upgrade

# Run seeding
echo "Seeding database..."
python3 -m flask seed

echo "Database reboot and seeding complete."
