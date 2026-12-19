from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.auth.dependencies import require_operator
from src.auth.models import User
from src.db.session import get_db
from src.queues.schemas import CallNextResponse, QueueOut
from src.queues.service import call_next_token, get_queue_by_id, list_active_queues
from src.utils.notifications import notify_token_called

router = APIRouter(prefix="/queues", tags=["Queues"])

@router.post("/{queue_id}/call-next", response_model=CallNextResponse)
def advance_queue(
    queue_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_operator: User = Depends(require_operator),
):
    result, notification_payload = call_next_token(
    db, queue_id=queue_id, actor_user_id=current_operator.id
)

    if notification_payload:
        background_tasks.add_task(notify_token_called, **notification_payload)

    return result


@router.get("", response_model=list[QueueOut])
def get_queues(db: Session = Depends(get_db)):
    return list_active_queues(db)


@router.get("/{queue_id}", response_model=QueueOut)
def get_queue(queue_id: int, db: Session = Depends(get_db)):
    queue = get_queue_by_id(db, queue_id)
    if not queue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Queue not found",
        )
    return queue