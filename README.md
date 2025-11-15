# BlitzTrack - High-Performance Website Analytics Backend

A scalable analytics backend service built with FastAPI that handles high-volume event ingestion through asynchronous processing.

## Architecture Overview

The system consists of three independent services that work together to provide fast event ingestion and reliable reporting:

### Service 1: Ingestion API (Port 8001)
- **Purpose**: Ultra-fast event ingestion endpoint
- **Key Feature**: Returns immediately after queueing events (non-blocking)
- **Technology**: FastAPI + Redis Queue

### Service 2: Background Processor
- **Purpose**: Asynchronously processes queued events and writes to database
- **Key Feature**: Continuously polls Redis queue and persists to PostgreSQL
- **Technology**: Python Worker + SQLAlchemy

### Service 3: Reporting API (Port 8002)
- **Purpose**: Provides aggregated analytics data
- **Key Feature**: Reads from PostgreSQL and returns summarized statistics
- **Technology**: FastAPI + PostgreSQL Aggregations

## Architecture Decision: Asynchronous Processing

### Why Redis Queue?
- **Speed**: Redis provides sub-millisecond enqueue operations
- **Reliability**: Persistent storage prevents data loss during restarts
- **Scalability**: Multiple processors can consume from the same queue
- **Decoupling**: Ingestion service doesn't wait for database writes

### Data Flow:
1. Client sends event to Ingestion API
2. Ingestion API validates and immediately queues to Redis
3. Client receives 202 Accepted response (no waiting)
4. Background processor pulls from Redis queue
5. Processor writes to PostgreSQL database
6. Reporting API reads aggregated data from PostgreSQL

## Database Schema

### Events Table
```sql
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    site_id VARCHAR NOT NULL,
    event_type VARCHAR NOT NULL,
    path VARCHAR NOT NULL,
    user_id VARCHAR NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_events_site_id ON events(site_id);
CREATE INDEX idx_events_user_id ON events(user_id);
CREATE INDEX idx_events_timestamp ON events(timestamp);
```

### Key Design Points:
- **site_id**: Groups events by website
- **user_id**: Enables unique user counting
- **timestamp**: Allows date-based filtering
- **Indexes**: Optimized for common query patterns

## Setup Instructions

### Option 1: Docker (Recommended)

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd BlitzTrack
   cp .env.example .env
   ```

2. **Start Services**
   ```bash
   docker-compose up -d
   ```

3. **Verify Setup**
   ```bash
   docker-compose ps
   # All services should be running and healthy
   ```

### Option 2: Local Development

1. **Prerequisites**
   - Python 3.11+
   - PostgreSQL 15+
   - Redis 7+

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup Database**
   ```bash
   # Create database
   createdb analytics
   
   # Run migrations
   alembic upgrade head
   ```

4. **Start Services**
   ```bash
   # Make script executable (Unix/Linux/Mac)
   chmod +x start_services.sh
   
   # Start all services
   ./start_services.sh
   ```

   Or start manually:
   ```bash
   # Terminal 1 - Ingestion Service
   INGESTION_PORT=8001 python ingestion/main.py
   
   # Terminal 2 - Processor Service
   python processor/main.py
   
   # Terminal 3 - Reporting Service
   REPORTING_PORT=8002 python reporting/main.py
   ```

## API Usage

### Health Checks
```bash
# Ingestion Service Health
curl http://localhost:8001/health

# Reporting Service Health
curl http://localhost:8002/health
```

### POST /event - Ingest Analytics Event
```bash
curl -X POST http://localhost:8001/event \
  -H "Content-Type: application/json" \
  -d '{
    "site_id": "site-abc-123",
    "event_type": "page_view",
    "path": "/pricing",
    "user_id": "user-xyz-789",
    "timestamp": "2025-11-12T19:30:01Z"
  }'
```

**Expected Response:**
```json
{
  "status": "accepted",
  "message": "Event queued for processing"
}
```

### GET /stats - Get Analytics Summary
```bash
# Get stats for today
curl "http://localhost:8002/stats?site_id=site-abc-123"

# Get stats for specific date
curl "http://localhost:8002/stats?site_id=site-abc-123&date=2025-11-12"
```

**Expected Response:**
```json
{
  "site_id": "site-abc-123",
  "date": "2025-11-12",
  "total_views": 1450,
  "unique_users": 212,
  "top_paths": [
    {
      "path": "/pricing",
      "views": 700
    },
    {
      "path": "/blog/post-1",
      "views": 500
    },
    {
      "path": "/",
      "views": 250
    }
  ]
}
```

## Testing

### Automated Test Suite
```bash
python test_api.py
```

This script tests:
- Health check endpoints
- Single event ingestion
- Multiple event ingestion
- Reporting API functionality

### Manual Testing
1. **Ingest Events**
   ```bash
   # Send multiple events
   for i in {1..10}; do
     curl -X POST http://localhost:8001/event \
       -H "Content-Type: application/json" \
       -d "{
         \"site_id\": \"site-abc-123\",
         \"event_type\": \"page_view\",
         \"path\": \"/pricing\",
         \"user_id\": \"user-$i\",
         \"timestamp\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"
       }"
   done
   ```

2. **Check Stats**
   ```bash
   # Wait a few seconds for processing
   sleep 5
   
   # Get aggregated stats
   curl "http://localhost:8002/stats?site_id=site-abc-123"
   ```

## Performance Characteristics

### Ingestion Performance
- **Response Time**: <10ms (queue operation only)
- **Throughput**: 10,000+ events/second per instance
- **Scalability**: Horizontal scaling via load balancer

### Processing Performance
- **Batch Size**: Single event processing (real-time)
- **Latency**: <100ms from queue to database
- **Reliability**: Redis persistence prevents data loss

### Reporting Performance
- **Query Time**: <50ms for typical date ranges
- **Caching**: Can be added via Redis for frequently accessed stats
- **Scalability**: Read replicas for high query volume

## Monitoring & Scaling

### Monitoring Points
- Redis queue length
- Database connection pool
- API response times
- Error rates

### Scaling Strategies
- **Ingestion**: Add more instances behind load balancer
- **Processing**: Add more worker processes
- **Reporting**: Add read replicas and caching

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| DATABASE_URL | postgresql://user:password@localhost:5432/analytics | PostgreSQL connection string |
| REDIS_URL | redis://localhost:6379/0 | Redis connection string |
| INGESTION_PORT | 8001 | Ingestion API port |
| REPORTING_PORT | 8002 | Reporting API port |

## Troubleshooting

### Common Issues

1. **Events not appearing in stats**
   - Check processor service is running
   - Verify Redis connection
   - Check database connectivity

2. **Slow ingestion responses**
   - Check Redis latency
   - Verify network connectivity
   - Monitor system resources

3. **Database connection errors**
   - Verify PostgreSQL is running
   - Check connection string
   - Ensure database exists

### Logs
```bash
# Docker logs
docker-compose logs ingestion
docker-compose logs processor
docker-compose logs reporting

# Local logs (if running locally)
# Logs are printed to console
```

## Development

### Adding New Event Types
1. Update validation in `ingestion/main.py`
2. Update aggregation logic in `reporting/main.py`
3. Add tests in `test_api.py`

### Database Migrations
```bash
# Create new migration
alembic revision --autogenerate -m "Add new feature"

# Apply migration
alembic upgrade head
```

## License

MIT License - feel free to use this project for your analytics needs!
