from datetime import datetime
from pydantic import BaseModel, ConfigDict


class TokenOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    queue_id: int
    user_id: int
    token_number: int
    status: str
    created_at: datetime
    called_at: datetime | None = None
    completed_at: datetime | None = None