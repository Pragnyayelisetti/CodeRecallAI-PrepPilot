"""Local configuration validation. Only human-readable hints leave this module."""

import os
import ssl
import smtplib
from dataclasses import dataclass, field


@dataclass(frozen=True)
class MailServer:
    host: str
    port: int
    sender: str = field(repr=False)
    username: str = field(repr=False)
    password: str = field(repr=False)


def otp_mode():
    return os.getenv("OTP_MODE", "smtp").strip().lower()


def mail_server():
    host = os.getenv("SMTP_HOST", "").strip().lower()
    user = os.getenv("SMTP_USER", "").strip()
    sender = os.getenv("SMTP_FROM", "").strip() or user
    password = os.getenv("SMTP_PASSWORD", "")
    if not host or not sender:
        raise ValueError(
            "Set SMTP_HOST and SMTP_USER or SMTP_FROM in backend/.env, then restart."
        )
    try:
        port = int(os.getenv("SMTP_PORT") or "587")
        if not 1 <= port <= 65535:
            raise ValueError()
    except ValueError:
        raise ValueError(
            "Check SMTP_PORT in backend/.env. Gmail uses 587 or 465."
        ) from None
    if host == "smtp.gmail.com":
        if port not in (587, 465):
            raise ValueError("Use SMTP_PORT=587 or 465 for Gmail.")
        if "@" not in user or user.lower() in (
            "yourmail@gmail.com",
            "your-email@gmail.com",
        ):
            raise ValueError(
                "Set SMTP_USER and SMTP_FROM to the sender's real Gmail address."
            )
        # Google displays the app password in four groups. Do not change other providers' passwords.
        password = "".join(password.split())
        if len(password) != 16 or not password.isascii() or not password.isalnum():
            raise ValueError(
                "Set SMTP_PASSWORD to the sender's 16-character Google App Password, then restart."
            )
    if user and not password:
        raise ValueError(
            "SMTP_PASSWORD is empty. Save the sender's SMTP credential in backend/.env and restart."
        )
    return MailServer(host, port, sender, user, password)


def send_error(exc):
    if isinstance(exc, smtplib.SMTPAuthenticationError):
        return (
            "SMTP sign-in failed. For Gmail, create a new App Password under the SMTP_USER account, then restart."
            if os.getenv("SMTP_HOST", "").strip().lower() == "smtp.gmail.com"
            else "SMTP sign-in failed. Check SMTP_USER and SMTP_PASSWORD."
        )
    if isinstance(exc, smtplib.SMTPSenderRefused):
        return "Sender rejected. Check that SMTP_FROM is authorized for SMTP_USER."
    if isinstance(exc, smtplib.SMTPRecipientsRefused):
        return "Mail server rejected the recipient. Check the sign-in email and retry."
    if isinstance(exc, ssl.SSLError):
        return "SMTP TLS connection failed. Check your computer clock, certificates and SMTP_PORT."
    if isinstance(exc, smtplib.SMTPNotSupportedError):
        return "Mail server does not support the configured TLS or sign-in method. Check SMTP_HOST and SMTP_PORT."
    if isinstance(exc, smtplib.SMTPDataError):
        return "Mail provider declined delivery. Check the sender's sending limits and try later."
    if isinstance(exc, OSError):
        return "Cannot reach the SMTP server. Check network access to SMTP_HOST and SMTP_PORT."
    return "Email delivery failed. Check backend/.env with Check-Email.cmd."
