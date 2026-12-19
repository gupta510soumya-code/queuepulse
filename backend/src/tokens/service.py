from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.queues.models import Queue
from src.tokens.models import QueueToken, QueueEvent


def issue_token(db: Session, queue_id: int, user_id: int) -> QueueToken:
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
    if not queue.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Queue is not active",
        )

    existing = (
        db.query(QueueToken)
        .filter(
            QueueToken.queue_id == queue_id,
            QueueToken.user_id == user_id,
            QueueToken.status.in_(["waiting", "called"]),
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an active token in this queue",
        )

    queue.last_issued_number += 1
    token = QueueToken(
        queue_id=queue_id,
        user_id=user_id,
        token_number=queue.last_issued_number,
        status="waiting",
    )
    db.add(token)
    db.flush()
    db.add(QueueEvent(token_id=token.id, actor_user_id=user_id, action="issued"))

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have an active token in this queue",
        )

    db.refresh(token)
    return token


def get_user_tokens(db: Session, user_id: int) -> list[QueueToken]:
    return (
        db.query(QueueToken)
        .filter(QueueToken.user_id == user_id)
        .order_by(QueueToken.created_at.desc())
        .all()
    )


def cancel_token(db: Session, token_id: int, user_id: int) -> QueueToken:
    token = db.get(QueueToken, token_id)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Token not found",
        )
    if token.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not own this token",
        )
    if token.status != "waiting":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel a token with status '{token.status}'",
        )

    token.status = "cancelled"
    db.add(QueueEvent(token_id=token.id, actor_user_id=user_id, action="cancelled"))
    db.commit()
    db.refresh(token)
    return token