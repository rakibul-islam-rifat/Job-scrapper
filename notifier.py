import logging
import os
import smtplib
import socket
import time
from email.message import EmailMessage

from dotenv import load_dotenv

logger: logging.Logger = logging.getLogger(__name__)


def load_keys() -> tuple[str, str]:
    load_dotenv()
    Email: str | None = os.getenv("EMAIL")
    password: str | None = os.getenv("APP_PASSWORD")

    if not Email or not password:
        logger.error("Email or Password Was Undetected in Your .env file")
        raise TypeError("Email or Password Was Undetected in Your .env file")

    return Email, password


def build_message(
    sub: str, From: str, To: str, plain: str, html_text: str
) -> EmailMessage:
    msg = EmailMessage()
    msg["Subject"] = sub
    msg["From"] = From
    msg["To"] = To
    msg.set_content(plain)
    msg.add_alternative(html_text, subtype="html")
    return msg


def connect_server(
    Email: str, password: str, msg: EmailMessage, max_attempts: int = 3
) -> None:
    last_error = None

    for attempt in range(1, max_attempts + 1):
        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=10) as server:
                server.ehlo()
                server.starttls()
                server.login(Email, password)
                server.send_message(msg)
            logger.info("Email Sent Successfully!")
            return

        except smtplib.SMTPAuthenticationError:
            logger.critical(
                "Login Failed. Check Email or Password from .env and Restart"
            )
            raise

        except smtplib.SMTPRecipientsRefused as e:
            logger.critical(
                "Bad recipient address: %s. Check Email or Password from .env and Restart",
                e.recipients,
            )
            raise ValueError(
                f"Bad recipient address: {e.recipients}. Check Email or Password from .env and Restart"
            ) from e

        except (smtplib.SMTPException, TimeoutError, socket.gaierror) as e:
            last_error = e
            logger.warning("Attempt - %d failed: %s", attempt, e)
            time.sleep(5)

    logger.error(
        "All %d attempts Executed, Failed to send message, Last Error: %s ...",
        max_attempts,
        last_error,
    )
    raise RuntimeError(
        "All {max_attempts} attempts Executed, Failed to send message, Last Error: {last_error} ..."
    )


def send_alert(sub: str, plain: str, html_text: str) -> None:
    Email, password = load_keys()
    msg: EmailMessage = build_message(
        sub, From=Email, To=Email, plain=plain, html_text=html_text
    )
    connect_server(Email, password, msg)
