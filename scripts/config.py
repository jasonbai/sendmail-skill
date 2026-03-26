#!/usr/bin/env python3
"""Configuration management for sendmail skill."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


class ConfigError(ValueError):
    """Raised when configuration is incomplete or invalid."""


@dataclass(frozen=True)
class Recipients:
    """Email recipient lists."""
    to: tuple[str, ...]
    cc: tuple[str, ...] = field(default_factory=tuple)
    bcc: tuple[str, ...] = field(default_factory=tuple)

    def has_recipients(self) -> bool:
        return bool(self.to) or bool(self.cc) or bool(self.bcc)


@dataclass(frozen=True)
class SMTPConfig:
    """SMTP server configuration."""
    host: str
    port: int
    security: str  # 'starttls', 'ssl', 'none'
    username: Optional[str]
    password: Optional[str]
    sender: str
    sender_name: Optional[str] = None


@dataclass(frozen=True)
class Signature:
    """Email signature configuration."""
    enabled: bool = False
    content: str = ""  # Markdown content
    html: Optional[str] = None  # Pre-rendered HTML (optional)


@dataclass(frozen=True)
class SendmailConfig:
    """Complete sendmail configuration."""
    smtp: SMTPConfig
    recipients: Recipients
    signature: Signature
    subject_prefix: str
    max_body_chars: int
    debug: bool


def load_config(
    config_file: Optional[str] = None,
    recipients_file: Optional[str] = None,
) -> SendmailConfig:
    """
    Load configuration from JSON files.

    Args:
        config_file: Path to config.json (SMTP settings)
        recipients_file: Path to recipients.json (to/cc/bcc lists)

    Returns:
        SendmailConfig with all settings loaded
    """
    # Find config files
    config_path = _find_config_file(config_file, "config.json")
    recipients_path = _find_config_file(recipients_file, "recipients.json")

    # Load config data
    config_data = _load_json_file(config_path, "config.json")
    recipients_data = _load_json_file(recipients_path, "recipients.json")

    # Build config objects
    smtp_config = _build_smtp_config(config_data)
    recipients = _build_recipients(recipients_data)
    signature = _build_signature(config_data)

    return SendmailConfig(
        smtp=smtp_config,
        recipients=recipients,
        signature=signature,
        subject_prefix=config_data.get("subject_prefix", ""),
        max_body_chars=config_data.get("max_body_chars", 50000),
        debug=config_data.get("debug", False),
    )


def _find_config_file(provided_path: Optional[str], filename: str) -> Optional[Path]:
    """Find configuration file in standard locations."""
    if provided_path:
        path = Path(provided_path)
        if path.exists():
            return path
        raise ConfigError(f"Config file not found: {provided_path}")

    # Search in standard locations
    candidates = [
        Path.cwd() / f"sendmail-{filename}",
        Path.home() / ".sendmail" / filename,
        Path(__file__).parent.parent / filename,  # Skill directory
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    return None


def _load_json_file(path: Optional[Path], name: str) -> dict:
    """Load JSON file and return dict."""
    if not path:
        raise ConfigError(
            f"{name} not found. Please create one in:\n"
            f"  - ./sendmail-{name} (current directory)\n"
            f"  - ~/.sendmail/{name} (home directory)\n"
            f"  - <skill-dir>/{name} (bundled with skill)"
        )

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Filter out keys starting with underscore (comments/help)
            return {k: v for k, v in data.items() if not k.startswith("_")}
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid JSON in {path}: {exc}")


def _build_smtp_config(data: dict) -> SMTPConfig:
    """Build SMTPConfig from loaded data."""
    smtp_data = data.get("smtp", {})
    sender_data = data.get("sender", {})

    # Required fields
    host = smtp_data.get("host", "").strip()
    if not host:
        raise ConfigError("config.json: smtp.host is required")

    sender_email = sender_data.get("email", "").strip()
    if not sender_email:
        raise ConfigError("config.json: sender.email is required")

    # Security and port
    security = smtp_data.get("security", "starttls").strip().lower()
    if security not in {"starttls", "ssl", "none"}:
        raise ConfigError("config.json: smtp.security must be 'starttls', 'ssl', or 'none'")

    port = smtp_data.get("port")
    if port is None:
        port = {"starttls": 587, "ssl": 465, "none": 25}[security]

    # Credentials
    username = smtp_data.get("username", "").strip() or None
    password = smtp_data.get("password", "").strip() or None

    return SMTPConfig(
        host=host,
        port=int(port),
        security=security,
        username=username,
        password=password,
        sender=sender_email,
        sender_name=sender_data.get("name", "").strip() or None,
    )


def _build_recipients(data: dict) -> Recipients:
    """Build Recipients from loaded data."""
    to_list = [str(e).strip() for e in data.get("to", []) if str(e).strip()]
    cc_list = [str(e).strip() for e in data.get("cc", []) if str(e).strip()]
    bcc_list = [str(e).strip() for e in data.get("bcc", []) if str(e).strip()]

    if not to_list and not cc_list and not bcc_list:
        raise ConfigError("recipients.json: at least one recipient (to/cc/bcc) is required")

    return Recipients(
        to=tuple(to_list),
        cc=tuple(cc_list),
        bcc=tuple(bcc_list),
    )


def _build_signature(data: dict) -> Signature:
    """Build Signature from loaded data."""
    sig_data = data.get("signature", {})

    if not sig_data:
        return Signature(enabled=False, content="")

    enabled = sig_data.get("enabled", False)
    content = sig_data.get("content", "")
    html = sig_data.get("html")  # Optional pre-rendered HTML

    return Signature(
        enabled=enabled,
        content=content,
        html=html if html else None,
    )
