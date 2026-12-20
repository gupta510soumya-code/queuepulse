from fastapi import FastAPI

from src.auth.models import User  # noqa: F401
from src.queues.models import Queue  # noqa: F401
from src.tokens.models import QueueToken  # noqa: F401
from src.auth.router import router as auth_router
from src.queues.router import router as queues_router
from src.tokens.router import router as tokens_router
from src.tokens.models import QueueToken, QueueEvent  # noqa: F401

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="QueuePulse API")
app.include_router(auth_router)
app.include_router(queues_router)
app.include_router(tokens_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)