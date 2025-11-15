import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import redis
import json
from datetime import datetime
from analytics_shared.models import Event

app = FastAPI(title="Analytics Ingestion Service")

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
redis_client = redis.from_url(REDIS_URL)

@app.post("/event")
async def ingest_event(event: Event):
    """
    Fast ingestion endpoint that validates and queues events immediately.
    Returns success without waiting for database write.
    """
    try:
        # Validate required fields
        if not event.site_id or not event.event_type:
            raise HTTPException(status_code=400, detail="site_id and event_type are required")
        
        # Prepare event for queue
        event_data = {
            "site_id": event.site_id,
            "event_type": event.event_type,
            "path": event.path,
            "user_id": event.user_id,
            "timestamp": event.timestamp.isoformat()
        }
        
        # Push to Redis queue for async processing
        redis_client.lpush("analytics_events", json.dumps(event_data))
        
        return JSONResponse(
            status_code=202,
            content={"status": "accepted", "message": "Event queued for processing"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to queue event: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ingestion"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("INGESTION_PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)
