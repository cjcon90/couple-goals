import smtplib
import ssl
from collections.abc import Callable
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from threading import Thread

from app import config


def send(to: str, subject: str, text: str, on_failure: Callable | None = None) -> None:
    """In the background, so a slow mail server never holds up a page."""
    if config.SMTP_HOST:
        Thread(target=deliver, args=(to, subject, text, on_failure)).start()


def deliver(to: str, subject: str, text: str, on_failure: Callable | None) -> None:
    message = EmailMessage()
    message["From"] = f"Couple Goals <{config.MAIL_FROM}>"
    message["To"] = to
    message["Subject"] = subject
    message["Date"] = formatdate()
    message["Message-ID"] = make_msgid(domain=config.MAIL_FROM.split("@")[1])
    message.set_content(text)
    try:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=30) as server:
            server.starttls(context=ssl.create_default_context())
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.send_message(message)
    except Exception:
        if on_failure:
            on_failure()
        raise
