#!/bin/bash

# Start all services locally (without Docker)
echo "Starting Analytics Services..."

# Start PostgreSQL and Redis (ensure they are running)
echo "Please ensure PostgreSQL and Redis are running locally"
echo "PostgreSQL: postgresql://user:password@localhost:5432/analytics"
echo "Redis: redis://localhost:6379/0"

# Start Ingestion Service
echo "Starting Ingestion Service on port 8001..."
cd "$(dirname "$0")"
INGESTION_PORT=8001 python ingestion/main.py &
INGESTION_PID=$!

# Start Processor Service
echo "Starting Processor Service..."
cd "$(dirname "$0")"
python processor/main.py &
PROCESSOR_PID=$!

# Start Reporting Service
echo "Starting Reporting Service on port 8002..."
cd "$(dirname "$0")"
REPORTING_PORT=8002 python reporting/main.py &
REPORTING_PID=$!

echo "All services started!"
echo "Ingestion: http://localhost:8001"
echo "Reporting: http://localhost:8002"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
trap "echo 'Stopping services...'; kill $INGESTION_PID $PROCESSOR_PID $REPORTING_PID; exit" INT
wait
