#!/bin/bash
set -e

echo "Initializing Superset..."

# Create admin user if it doesn't exist
superset fab create-admin \
    --username admin \
    --firstname Admin \
    --lastname User \
    --email admin@superset.com \
    --password admin || true

# Initialize the database
superset db upgrade

# Load examples (optional - comment out if not needed)
# superset load_examples

# Initialize roles and permissions
superset init

echo "Superset initialization complete!"
echo "Access Superset at http://localhost:8088"
echo "Username: admin"
echo "Password: admin"
