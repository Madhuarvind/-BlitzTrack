import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, date
from typing import Optional
from analytics_shared.database import get_db, EventTable
from analytics_shared.models import StatsResponse

app = FastAPI(title="Analytics Reporting Service")

@app.get("/stats", response_model=StatsResponse)
async def get_stats(
    site_id: str = Query(..., description="Site ID to get stats for"),
    date_param: Optional[str] = Query(None, alias="date", description="Date in YYYY-MM-DD format")
):
    """
    Get aggregated statistics for a specific site and optional date.
    Returns total views, unique users, and top paths.
    """
    try:
        # Parse date or use today
        if date_param:
            target_date = datetime.strptime(date_param, "%Y-%m-%d").date()
        else:
            target_date = date.today()
        
        # Get database session
        db = next(get_db())
        
        try:
            # Base query for the specific site and date
            base_query = db.query(EventTable).filter(
                EventTable.site_id == site_id,
                func.date(EventTable.timestamp) == target_date
            )
            
            # Get total page views
            total_views = base_query.filter(EventTable.event_type == "page_view").count()
            
            # Get unique users
            unique_users = base_query.distinct(EventTable.user_id).count()
            
            # Get top paths by page views
            top_paths_query = base_query.filter(EventTable.event_type == "page_view")\
                .group_by(EventTable.path)\
                .order_by(desc(func.count(EventTable.path)))\
                .limit(10)
            
            top_paths = []
            for path, count in db.query(
                EventTable.path, 
                func.count(EventTable.path).label('views')
            ).filter(
                EventTable.site_id == site_id,
                func.date(EventTable.timestamp) == target_date,
                EventTable.event_type == "page_view"
            ).group_by(EventTable.path)\
            .order_by(desc('views'))\
            .limit(10)\
            .all():
                top_paths.append({"path": path, "views": count})
            
            return StatsResponse(
                site_id=site_id,
                date=target_date.strftime("%Y-%m-%d"),
                total_views=total_views,
                unique_users=unique_users,
                top_paths=top_paths
            )
            
        finally:
            db.close()
            
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve stats: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "reporting"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("REPORTING_PORT", 8002))
    uvicorn.run(app, host="0.0.0.0", port=port)
