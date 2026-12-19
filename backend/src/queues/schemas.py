from pydantic import BaseModel, ConfigDict
from src.tokens.schemas import TokenOut


class CallNextResponse(BaseModel):
    queue_id: int
    completed_token_number: int | None = None
    called_token: TokenOut | None = None
    message: str


class QueueOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    location: str
    is_active: bool
    current_token_number: int
    last_issued_number: int
    waiting_count: int
    estimated_wait_minutes: int