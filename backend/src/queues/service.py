from sqlalchemy import func
from sqlalchemy.orm import Session

from src.queues.models import Queue
from src.queues.schemas import QueueOut
from src.tokens.models import QueueToken

AVG_MINUTES_PER_TOKEN = 3

from datetime import datetime, timezone
from fastapi import HTTPException, status
from src.tokens.models import QueueEvent, QueueToken

from src.auth.models import User


def call_next_token(
    db: Session, queue_id: int, actor_user_id: int
) -> tuple[dict, dict | None]:
    now = datetime.now(timezone.utc)

    queue = (
        db.query(Queue)
        .filter(Queue.id == queue_id)
        .with_for_update()
        .first()
    )
    if not queue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Queue not found",
        )

    # 1. Mark currently called token (if any) as completed
    current_called = (
        db.query(QueueToken)
        .filter(QueueToken.queue_id == queue_id, QueueToken.status == "called")
        .first()
    )
    completed_number = None
    if current_called:
        current_called.status = "completed"
        current_called.completed_at = now
        completed_number = current_called.token_number
        db.add(
            QueueEvent(
                token_id=current_called.id,
                actor_user_id=actor_user_id,
                action="completed",
            )
        )

    # 2. Pick the next waiting token in sequential order
    next_token = (
        db.query(QueueToken)
        .filter(QueueToken.queue_id == queue_id, QueueToken.status == "waiting")
        .order_by(QueueToken.token_number.asc())
        .first()
    )

    notification_payload = None
    if next_token:
        next_token.status = "called"
        next_token.called_at = now
        queue.current_token_number = next_token.token_number
        message = f"Token #{next_token.token_number} called."
        db.add(
            QueueEvent(
                token_id=next_token.id,
                actor_user_id=actor_user_id,
                action="called",
            )
        )

        passenger = db.get(User, next_token.user_id)
        if passenger:
            notification_payload = {
                "user_email": passenger.email,
                "queue_name": queue.name,
                "token_number": next_token.token_number,
            }
    else:
        queue.current_token_number = 0
        message = "No waiting tokens in queue."

    db.commit()
    if next_token:
        db.refresh(next_token)

    result = {
        "queue_id": queue.id,
        "completed_token_number": completed_number,
        "called_token": next_token,
        "message": message,
    }
    return result, notification_payload

def _build_queue_out(db: Session, queue: Queue) -> QueueOut:
    waiting_count = (
        db.query(func.count(QueueToken.id))
        .filter(QueueToken.queue_id == queue.id, QueueToken.status == "waiting")
        .scalar()
        or 0
    )
    return QueueOut(
        id=queue.id,
        name=queue.name,
        location=queue.location,
        is_active=queue.is_active,
        current_token_number=queue.current_token_number,
        last_issued_number=queue.last_issued_number,
        waiting_count=waiting_count,
        estimated_wait_minutes=waiting_count * AVG_MINUTES_PER_TOKEN,
    )


def list_active_queues(db: Session) -> list[QueueOut]:
    queues = (
        db.query(Queue)
        .filter(Queue.is_active.is_(True))
        .order_by(Queue.id.asc())
        .all()
    )
    return [_build_queue_out(db, q) for q in queues]


def get_queue_by_id(db: Session, queue_id: int) -> QueueOut | None:
    queue = db.get(Queue, queue_id)
    if not queue:
        return None
    return _build_queue_out(db, queue)