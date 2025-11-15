from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class Event(BaseModel):
    site_id: str
    event_type: str
    path: str
    user_id: str
    timestamp: datetime

class StatsResponse(BaseModel):
    site_id: str
    date: str
    total_views: int
    unique_users: int
    top_paths: list[dict[str, int]]
