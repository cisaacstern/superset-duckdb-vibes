# Superset + DuckDB Spatial Data Explorer

This project provides a bare-bones setup for exploring spatial parquet data using Apache Superset with DuckDB as the backend. DuckDB can query parquet files directly without needing to load them into a traditional database first.

## Dataset

The example dataset (`get-events.example-return.parquet`) contains 784 spatial event records with the following structure:

- **id**: Unique event identifier
- **time**: Event timestamp with timezone
- **event_type**: Type of event (e.g., bird_sighting_rep, injured_animal_rep)
- **event_category**: Category (e.g., testing, monitoring)
- **reported_by**: Complex struct with reporter information
- **geometry**: Spatial geometry data (WKB format)
- **serial_number**: Sequential number
- **__index_level_0__**: Original pandas index

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.8+

### 1. Set up Python environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Start Superset

```bash
# Start the Superset container
docker-compose up -d

# Wait for Superset to initialize (this may take a few minutes)
# Check logs with: docker-compose logs -f superset
```

### 3. Set up DuckDB connection

Once Superset is running, set up the DuckDB connection and dataset:

```bash
# Activate your virtual environment if not already active
source venv/bin/activate

# Run the setup script
python3 setup-duckdb-connection.py
```

### 4. Access Superset

- **URL**: http://localhost:8088
- **Username**: admin
- **Password**: admin

## Using the System

### SQL Lab

1. Go to **SQL Lab** → **SQL Editor**
2. Select the **DuckDB_Events** database
3. Try some example queries:

```sql
-- Basic data exploration
SELECT COUNT(*) as total_events FROM events_data;

-- Events by type
SELECT event_type, COUNT(*) as count 
FROM events_data 
GROUP BY event_type 
ORDER BY count DESC;

-- Events over time
SELECT DATE_TRUNC('month', time) as month, COUNT(*) as events
FROM events_data 
GROUP BY month 
ORDER BY month;

-- Spatial data exploration (geometry is in WKB format)
SELECT id, time, event_type, 
       ST_AsText(ST_GeomFromWKB(geometry)) as geometry_text
FROM events_data 
LIMIT 5;
```

### Creating Charts and Dashboards

1. Go to **Charts** → **+ Chart**
2. Select the **events_data** dataset
3. Choose your visualization type
4. Configure your chart using the available columns

### Working with Spatial Data

The geometry column contains spatial data in WKB (Well-Known Binary) format. You can use DuckDB's spatial functions to work with it:

```sql
-- Extract coordinates
SELECT id, 
       ST_X(ST_GeomFromWKB(geometry)) as longitude,
       ST_Y(ST_GeomFromWKB(geometry)) as latitude
FROM events_data;

-- Create a simple map visualization
SELECT 
    ST_X(ST_GeomFromWKB(geometry)) as longitude,
    ST_Y(ST_GeomFromWKB(geometry)) as latitude,
    event_type,
    time
FROM events_data
WHERE geometry IS NOT NULL;
```

## Project Structure

```
superset-duckdb-vibes/
├── docker-compose.yml              # Docker Compose configuration
├── superset_config.py             # Superset configuration
├── init-superset.sh               # Superset initialization script
├── setup-duckdb-connection.py     # Script to set up DuckDB connection
├── requirements.txt               # Python dependencies
├── get-events.example-return.parquet  # Example dataset
└── README.md                      # This file
```

## Configuration Details

### DuckDB Integration

- **Engine**: Uses `duckdb-engine` to connect Superset to DuckDB
- **Data Access**: Queries parquet files directly without loading into database
- **SQL URI**: `duckdb:////app/data/events.duckdb`

### Superset Configuration

- **Metadata Database**: SQLite (for simplicity)
- **Security**: Disabled CSRF and other security features for development
- **Features**: SQL Lab enabled, template processing enabled

## Troubleshooting

### Container Issues

```bash
# Check container status
docker-compose ps

# View logs
docker-compose logs superset

# Restart services
docker-compose restart
```

### Connection Issues

1. Ensure DuckDB connection is created properly
2. Check that the parquet file is accessible at `/app/data/get-events.example-return.parquet`
3. Verify the SQL query syntax in SQL Lab

### Performance Tips

- DuckDB is very efficient with parquet files
- Use `LIMIT` clauses when exploring large datasets
- Consider creating views for commonly used queries

## Adding Your Own Data

To use your own parquet files:

1. Place your `.parquet` file in the project directory
2. Update the volume mount in `docker-compose.yml`:
   ```yaml
   - ./your-file.parquet:/app/data/your-file.parquet:ro
   ```
3. Modify the SQL in `setup-duckdb-connection.py` to point to your file:
   ```python
   "sql": "SELECT * FROM parquet_scan('/app/data/your-file.parquet')"
   ```

## Stopping the Project

```bash
# Stop containers
docker-compose down

# Remove volumes (optional - will delete Superset data)
docker-compose down -v
```

## Next Steps

1. **Explore the data**: Use SQL Lab to understand your dataset better
2. **Create visualizations**: Build charts for your spatial and temporal data
3. **Build dashboards**: Combine multiple charts into comprehensive dashboards
4. **Customize**: Modify the configuration for your specific needs
5. **Scale**: Consider moving to a production-ready setup with proper databases

## Notes

- This is a development setup - not suitable for production
- The admin credentials are hardcoded for simplicity
- DuckDB runs in-process and stores data in the container
- Spatial functions require DuckDB's spatial extension (loaded automatically)