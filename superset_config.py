# Superset configuration file
import os

# Database configuration - using SQLite for metadata
SQLALCHEMY_DATABASE_URI = 'sqlite:////app/superset_home/superset.db'

# Secret key for session management
SECRET_KEY = os.environ.get('SUPERSET_SECRET_KEY', 'your-secret-key-change-this-in-production')

# Enable DuckDB support
FEATURE_FLAGS = {
    'ENABLE_TEMPLATE_PROCESSING': True,
}

# Allow DuckDB connections
PREVENT_UNSAFE_DB_CONNECTIONS = False

# Cache configuration
CACHE_CONFIG = {
    'CACHE_TYPE': 'simple',
}

# Enable CORS for development
ENABLE_CORS = True
CORS_OPTIONS = {
    'origins': ['http://localhost:3000', 'http://localhost:8088'],
    'methods': ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
    'allow_headers': ['Content-Type', 'Authorization'],
}

# Logging
ENABLE_TIME_ROTATE = True

# Security
WTF_CSRF_ENABLED = False  # Disable CSRF for development
WTF_CSRF_TIME_LIMIT = None

# Allow embedding in iframes (for development)
TALISMAN_ENABLED = False

# Async query configuration
SUPERSET_ASYNC_QUERY_TIMEOUT = 60

# Enable SQL Lab
SUPERSET_FEATURE_FLAGS = {
    'ENABLE_TEMPLATE_PROCESSING': True,
    'SQL_VALIDATORS_BY_ENGINE': {},
}
