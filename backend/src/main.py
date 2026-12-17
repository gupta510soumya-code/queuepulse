from fastapi import FastAPI

from src.auth.models import User  # noqa: F401
from src.queues.models import Queue  # noqa: F401
from src.tokens.models import QueueToken  # noqa: F401
from src.auth.router import router as auth_router

app = FastAPI(title="QueuePulse API")
app.include_router(auth_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}