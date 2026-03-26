#!/usr/bin/env python3
"""SMTP email sender with HTML support."""

from __future__ import annotations

import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from config import SendmailConfig


def send_html_email(
    config: SendmailConfig,
    subject: str,
    html_content: str,
    text_content: Optional[str] = None,
) -> None:
    """
    Send an HTML email with optional plain text fallback.

    Args:
        config: Sendmail configuration
        subject: Email subject
        html_content: HTML body content
        text_content: Optional plain text fallback
    """
    if not config.recipients.has_recipients():
        raise ValueError("No recipients configured")

    # Create message
    message = MIMEMultipart("alternative")
    message["From"] = _format_sender(config.smtp)
    message["To"] = ", ".join(config.recipients.to)

    if config.recipients.cc:
        message["Cc"] = ", ".join(config.recipients.cc)

    if config.recipients.bcc:
        message["Bcc"] = ", ".join(config.recipients.bcc)

    message["Subject"] = f"{config.subject_prefix}{subject}"

    # Add plain text part (fallback)
    if text_content:
        message.attach(MIMEText(text_content, "plain", "utf-8"))

    # Add HTML part
    message.attach(MIMEText(html_content, "html", "utf-8"))

    # Build recipient list (BCC not in headers but in actual recipients)
    all_recipients = list(config.recipients.to)
    all_recipients.extend(config.recipients.cc)
    all_recipients.extend(config.recipients.bcc)

    # Send
    _send_via_smtp(config.smtp, message, all_recipients, config.debug)


def _format_sender(smtp_config) -> str:
    """Format sender with optional display name."""
    if smtp_config.sender_name:
        return f"{smtp_config.sender_name} <{smtp_config.sender}>"
    return smtp_config.sender


def _send_via_smtp(smtp_config, message, recipients: list[str], debug: bool) -> None:
    """Send message via SMTP."""
    ssl_context = ssl.create_default_context()

    # Choose client based on security mode
    if smtp_config.security == "ssl":
        client_cls = smtplib.SMTP_SSL
        client_kwargs = {
            "host": smtp_config.host,
            "port": smtp_config.port,
            "context": ssl_context,
            "timeout": 30,
        }
    else:
        client_cls = smtplib.SMTP
        client_kwargs = {
            "host": smtp_config.host,
            "port": smtp_config.port,
            "timeout": 30,
        }

    with client_cls(**client_kwargs) as client:
        if debug and hasattr(client, "set_debuglevel"):
            client.set_debuglevel(1)

        client.ehlo()

        # Upgrade to TLS if using STARTTLS
        if smtp_config.security == "starttls":
            client.starttls(context=ssl_context)
            client.ehlo()

        # Authenticate if credentials provided
        if smtp_config.username and smtp_config.password:
            client.login(smtp_config.username, smtp_config.password)

        # Send
        client.sendmail(smtp_config.sender, recipients, message.as_string())
