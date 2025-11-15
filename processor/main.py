import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import redis
import json
import time
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from analytics_shared.database import SessionLocal, EventTable, create_tables

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EventProcessor:
    def __init__(self):
        REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        self.redis_client = redis.from_url(REDIS_URL)
        create_tables()  # Ensure tables exist
        
    def process_events(self):
        """
        Background worker that continuously processes events from Redis queue
        and writes them to the database.
        """
        logger.info("Starting event processor...")
        
        while True:
            try:
                # Pop event from queue (blocking with timeout)
                _, event_data = self.redis_client.brpop("analytics_events", timeout=5)
                
                if event_data:
                    event = json.loads(event_data)
                    self.save_event_to_db(event)
                    logger.info(f"Processed event: {event['site_id']} - {event['event_type']}")
                    
            except redis.RedisError as e:
                logger.error(f"Redis error: {e}")
                time.sleep(1)  # Wait before retrying
            except Exception as e:
                logger.error(f"Processing error: {e}")
                time.sleep(1)  # Wait before retrying
    
    def save_event_to_db(self, event_data):
        """
        Save event to PostgreSQL database.
        """
        db = SessionLocal()
        try:
            # Parse timestamp
            timestamp = datetime.fromisoformat(event_data['timestamp'].replace('Z', '+00:00'))
            
            event = EventTable(
                site_id=event_data['site_id'],
                event_type=event_data['event_type'],
                path=event_data['path'],
                user_id=event_data['user_id'],
                timestamp=timestamp
            )
            
            db.add(event)
            db.commit()
            logger.debug(f"Saved event to database: {event.id}")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            db.close()

if __name__ == "__main__":
    processor = EventProcessor()
    processor.process_events()
