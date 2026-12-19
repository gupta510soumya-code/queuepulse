import logging

logger = logging.getLogger("queuepulse.notifications")


def notify_token_called(user_email: str, queue_name: str, token_number: int) -> None:
    """
    Runs in FastAPI BackgroundTasks after the DB transaction commits.
    Swap this print/log for SMTP or a webhook later without slowing down call-next.
    """
    message = (
        f"[NOTIFICATION] To: {user_email} | "
        f"Your token #{token_number} for '{queue_name}' is now CALLED. "
        f"Please proceed to the counter."
    )
    print(message)
    logger.info(message)