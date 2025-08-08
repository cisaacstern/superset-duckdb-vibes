#!/usr/bin/env python3
"""
Idempotent script to create a DuckDB connection and dataset in Superset.
It checks for existing objects and creates them only if they don't exist.
"""

import requests
import json
import time

# --- Configuration ---
SUPERSET_URL = "http://localhost:8088"
USERNAME = "admin"
PASSWORD = "admin"
DATABASE_NAME = "DuckDB_Events"
DATASET_NAME = "events_data"
PARQUET_PATH = "/app/data/get-events.example-return.parquet"
# ---------------------

def get_access_token(session):
    """Login to Superset and return the access token."""
    login_payload = {
        "username": USERNAME,
        "password": PASSWORD,
        "provider": "db",
        "refresh": True,
    }
    try:
        response = session.post(f"{SUPERSET_URL}/api/v1/security/login", json=login_payload)
        response.raise_for_status()
        return response.json()["access_token"]
    except requests.exceptions.RequestException as e:
        raise Exception(f"Login failed: {e}")

def get_csrf_token(session):
    """Fetch the CSRF token from the login page."""
    try:
        response = session.get(f"{SUPERSET_URL}/login/")
        response.raise_for_status()
        # Simple parsing, might need to be more robust if HTML changes
        if 'csrf_token' in session.cookies:
            return session.cookies['csrf_token']
        return None
    except requests.exceptions.RequestException as e:
        print(f"Warning: Could not fetch CSRF token. Certain actions might fail. Error: {e}")
        return None

def get_existing_database(session, db_name):
    """Check if a database with the given name already exists."""
    params = {"q": json.dumps({"filters": [{"col": "database_name", "opr": "eq", "value": db_name}]})}
    try:
        response = session.get(f"{SUPERSET_URL}/api/v1/database/", params=params)
        response.raise_for_status()
        data = response.json()
        if data["count"] > 0:
            return data["result"][0]
        return None
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to check for existing database: {e}")

def create_database(session, db_name):
    """Create the DuckDB database connection in Superset."""
    db_payload = {
        "database_name": db_name,
        "sqlalchemy_uri": "duckdb:///",  # In-memory DuckDB
        "expose_in_sqllab": True,
        "allow_run_async": True,
        "allow_ctas": True,
        "allow_cvas": True,
        "allow_dml": True,
    }
    try:
        response = session.post(f"{SUPERSET_URL}/api/v1/database/", json=db_payload)
        response.raise_for_status()
        print(f"✅ Database '{db_name}' created successfully.")
        return response.json()["id"]
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to create database: {e.response.text}")

def get_existing_dataset(session, dataset_name, db_id):
    """Check if a dataset with the given name already exists for the database."""
    params = {
        "q": json.dumps({
            "filters": [
                {"col": "table_name", "opr": "eq", "value": dataset_name},
                {"col": "database", "opr": "rel_o_m", "value": db_id}
            ]
        })
    }
    try:
        response = session.get(f"{SUPERSET_URL}/api/v1/dataset/", params=params)
        response.raise_for_status()
        data = response.json()
        if data["count"] > 0:
            return data["result"][0]
        return None
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to check for existing dataset: {e}")

def create_dataset(session, dataset_name, db_id, sql_query):
    """Create a new dataset from a SQL query."""
    dataset_payload = {
        "database": db_id,
        "table_name": dataset_name,
        "sql": sql_query,
    }
    try:
        response = session.post(f"{SUPERSET_URL}/api/v1/dataset/", json=dataset_payload)
        response.raise_for_status()
        print(f"✅ Dataset '{dataset_name}' created successfully.")
        return response.json().get("id")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to create dataset: {e.response.text}")

def sync_dataset_columns(session, dataset_id):
    """Trigger a column sync for the newly created dataset."""
    try:
        response = session.put(f"{SUPERSET_URL}/api/v1/dataset/{dataset_id}/refresh")
        # This endpoint can return 200 or 202
        if response.status_code not in [200, 202]:
             raise requests.exceptions.RequestException(f"Sync trigger failed with status {response.status_code}")
        print(f"✅ Triggered column sync for dataset ID {dataset_id}.")
    except requests.exceptions.RequestException as e:
        # This is not a critical failure, so we just warn
        print(f"⚠️  Warning: Could not trigger column sync for dataset. Please sync columns manually in the UI. Error: {e}")


def main():
    """Main execution function."""
    print("🚀 Starting Superset setup...")
    
    # 1. Wait for Superset to be available
    print("⏳ Waiting for Superset to become available...")
    for _ in range(30):
        try:
            if requests.get(f"{SUPERSET_URL}/health").status_code == 200:
                print("✅ Superset is available.")
                break
        except requests.exceptions.ConnectionError:
            time.sleep(2)
    else:
        print("❌ Superset did not become available. Aborting.")
        return

    session = requests.Session()
    try:
        # 2. Authenticate
        print("🔐 Authenticating with Superset API...")
        access_token = get_access_token(session)
        session.headers.update({"Authorization": f"Bearer {access_token}"})
        
        csrf_token = get_csrf_token(session)
        if csrf_token:
            session.headers.update({"X-CSRFToken": csrf_token})
        
        # 3. Handle Database
        print(f"🗄️  Checking for database '{DATABASE_NAME}'...")
        database = get_existing_database(session, DATABASE_NAME)
        if database:
            db_id = database["id"]
            print(f"👍 Database '{DATABASE_NAME}' already exists (ID: {db_id}).")
        else:
            db_id = create_database(session, DATABASE_NAME)

        if not db_id:
             raise Exception("Could not get a valid database ID.")

        # 4. Handle Dataset
        print(f"📊 Checking for dataset '{DATASET_NAME}'...")
        dataset = get_existing_dataset(session, DATASET_NAME, db_id)
        if dataset:
            print(f"👍 Dataset '{DATASET_NAME}' already exists (ID: {dataset['id']}).")
        else:
            sql = f"""
            SELECT 
                id,
                time,
                event_type,
                event_category,
                reported_by,
                ST_AsText(ST_GeomFromWKB(geometry)) as geometry_wkt,
                ST_X(ST_GeomFromWKB(geometry)) as longitude,
                ST_Y(ST_GeomFromWKB(geometry)) as latitude,
                geometry as geometry_binary,
                serial_number,
                __index_level_0__
            FROM parquet_scan('{PARQUET_PATH}')
            WHERE geometry IS NOT NULL
            """
            dataset_id = create_dataset(session, DATASET_NAME, db_id, sql)
            if dataset_id:
                # Give Superset a moment to process before syncing
                time.sleep(2)
                sync_dataset_columns(session, dataset_id)

        print("\n🎉 Superset setup complete!")
        print(f"✅ URL: {SUPERSET_URL} (admin/admin)")

    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        return

if __name__ == "__main__":
    main()
