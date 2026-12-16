from src.db.session import SessionLocal
from src.auth.models import User  # noqa: F401
from src.queues.models import Queue
from src.tokens.models import QueueToken  # noqa: F401

db = SessionLocal()
try:
    db.query(Queue).delete()
    db.add_all([
        Queue(name="General Unreserved Counter 1", location="Main Concourse, Hall A"),
        Queue(name="Tatkal & Express Booking", location="Reservation Wing, Counter 4"),
        Queue(name="Senior Citizen & Priority Counter", location="Platform 1 Entrance, Counter 2"),
    ])
    db.commit()
    print("Seeded 3 train ticket queues.")
finally:
    db.close()