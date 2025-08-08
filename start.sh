#!/bin/bash
set -e

# Function to display help message
show_help() {
    echo "Usage: $0 {start|stop|down|restart|logs|reset}"
    echo "Commands:"
    echo "  start    - Start all services in detached mode."
    echo "  stop     - Stop all running services."
    echo "  down     - Stop and remove all services, networks, and volumes."
    echo "  restart  - Restart all services."
    echo "  logs     - Follow the logs of the superset service."
    echo "  reset    - Stop, remove everything, and restart from a clean slate."
    echo "  setup    - Run the Python setup script to configure Superset."
}

# --- Main Command Logic ---
COMMAND=$1

# Check if Docker is running, except for 'help' command
if [[ "$COMMAND" != "help" && "$COMMAND" != "" ]]; then
    if ! docker info > /dev/null 2>&1; then
        echo "❌ Docker is not running. Please start the Docker daemon and try again."
        exit 1
    fi
fi

case "$COMMAND" in
    start)
        echo "🚀 Starting Superset services in the background..."
        docker-compose up -d
        echo "✅ Services started. It might take a few minutes for Superset to be ready."
        echo "⏳ Running setup script to configure database and dataset..."
        ./start.sh setup
        ;;
    stop)
        echo "🛑 Stopping all services..."
        docker-compose stop
        echo "✅ Services stopped."
        ;;
    down)
        echo "🔥 Bringing down all services and removing volumes..."
        docker-compose down -v
        echo "✅ Environment has been completely removed."
        ;;
    restart)
        echo "🔄 Restarting all services..."
        docker-compose restart
        echo "✅ Services restarted."
        ;;
    logs)
        echo "📜 Tailing logs for the Superset container (Press Ctrl+C to exit)..."
        docker-compose logs -f superset
        ;;
    reset)
        echo "💣 Resetting the entire environment..."
        $0 down
        $0 start
        echo "✨ Environment has been reset."
        ;;
    setup)
        echo "🔧 Running the Superset configuration script..."
        # Activate virtual environment if it exists and run the script
        if [ -f "venv/bin/activate" ]; then
            source venv/bin/activate
            python3 setup-duckdb-connection.py
        else
            echo "🐍 Python virtual environment not found. Running with system python."
            echo "   It's recommended to create one: python3 -m venv venv && source venv/bin/activate"
            pip install -r requirements.txt
            python3 setup-duckdb-connection.py
        fi
        ;;
    *)
        show_help
        ;;
esac
