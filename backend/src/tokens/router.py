from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.auth.dependencies import get_current_user
from src.auth.models import User
from src.db.session import get_db
from src.tokens.schemas import TokenOut
from src.tokens.service import cancel_token, get_user_tokens, issue_token

router = APIRouter(tags=["Tokens"])


@router.post("/queues/{queue_id}/tokens", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def book_token(
    queue_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return issue_token(db, queue_id=queue_id, user_id=current_user.id)


@router.get("/tokens/me", response_model=list[TokenOut])
def my_tokens(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_tokens(db, user_id=current_user.id)


@router.patch("/tokens/{token_id}/cancel", response_model=TokenOut)
def cancel_my_token(
    token_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return cancel_token(db, token_id=token_id, user_id=current_user.id)