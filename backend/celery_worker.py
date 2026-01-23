"""Celery worker for async tasks."""
from celery import Celery
from backend.config import settings

# Create Celery app
celery_app = Celery(
    "decisionbox",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend
)

# Configure Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=240,  # 4 minutes
)


@celery_app.task(name="send_webhook")
def send_webhook(webhook_url: str, payload: dict, secret: str = None):
    """
    Send webhook notification asynchronously.
    
    Args:
        webhook_url: URL to send webhook to
        payload: Webhook payload
        secret: Optional secret for signature
        
    Returns:
        Success status
    """
    import httpx
    import hmac
    import hashlib
    import json
    
    try:
        headers = {"Content-Type": "application/json"}
        
        # Add signature if secret provided
        if secret:
            payload_str = json.dumps(payload)
            signature = hmac.new(
                secret.encode(),
                payload_str.encode(),
                hashlib.sha256
            ).hexdigest()
            headers["X-DecisionBox-Signature"] = signature
        
        # Send webhook
        response = httpx.post(
            webhook_url,
            json=payload,
            headers=headers,
            timeout=10.0
        )
        
        response.raise_for_status()
        return {"status": "success", "status_code": response.status_code}
        
    except Exception as e:
        # Log error and retry
        print(f"Webhook delivery failed: {e}")
        raise


@celery_app.task(name="process_event")
def process_event(event_id: int):
    """
    Process ingested event for learning.
    
    Args:
        event_id: Event identifier
        
    Returns:
        Processing result
    """
    from backend.database import SessionLocal
    from backend.models import Event
    
    db = SessionLocal()
    
    try:
        event = db.query(Event).filter(Event.id == event_id).first()
        
        if not event:
            return {"status": "error", "message": "Event not found"}
        
        # TODO: Implement event processing logic
        # For now, just mark as processed
        event.is_processed = True
        event.processed_at = datetime.utcnow()
        
        db.commit()
        
        return {"status": "success", "event_id": event_id}
        
    except Exception as e:
        print(f"Event processing failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    celery_app.start()
