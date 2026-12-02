"""Send a digest through Resend or plain SMTP. Secrets come from the environment only."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage

import httpx

from ..config import Settings
from .build import Digest


class DigestError(RuntimeError):
    """The digest is not configured, or sending failed."""


def _check(settings: Settings) -> None:
    if not settings.digest_enabled:
        raise DigestError("digest is off: set SIGNAL_RADAR_DIGEST_ENABLED=true to enable it")
    if not (settings.digest_from and settings.digest_to):
        raise DigestError("set SIGNAL_RADAR_DIGEST_FROM and SIGNAL_RADAR_DIGEST_TO")


def _send_resend(settings: Settings, digest: Digest) -> None:
    if not settings.resend_api_key:
        raise DigestError("set SIGNAL_RADAR_RESEND_API_KEY")
    try:
        response = httpx.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {settings.resend_api_key}"},
            json={
                "from": settings.digest_from,
                "to": [a.strip() for a in settings.digest_to.split(",") if a.strip()],
                "subject": digest.subject,
                "html": digest.html,
                "text": digest.text,
            },
            timeout=30,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise DigestError(f"resend failed: {type(exc).__name__}") from exc


def _send_smtp(settings: Settings, digest: Digest) -> None:
    if not settings.smtp_host:
        raise DigestError("set SIGNAL_RADAR_SMTP_HOST")
    message = EmailMessage()
    message["From"] = settings.digest_from
    message["To"] = settings.digest_to
    message["Subject"] = digest.subject
    message.set_content(digest.text)
    message.add_alternative(digest.html, subtype="html")
    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30) as server:
            server.starttls()
            if settings.smtp_user:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(message)
    except (OSError, smtplib.SMTPException) as exc:
        raise DigestError(f"smtp failed: {type(exc).__name__}") from exc


def send_digest(settings: Settings, digest: Digest) -> None:
    _check(settings)
    if settings.digest_provider == "resend":
        _send_resend(settings, digest)
    elif settings.digest_provider == "smtp":
        _send_smtp(settings, digest)
    else:
        raise DigestError(f"unknown digest provider: {settings.digest_provider!r} (use resend or smtp)")
