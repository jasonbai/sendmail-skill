#!/usr/bin/env python3
"""
Sendmail skill entry point.

Usage:
    python send_email.py --message-file <file> [options]
    python send_email.py --message "<text>" [options]
    python send_email.py --help

Options:
    --message-file <path>     Read message content from file
    --message "<text>"        Message content as string
    --subject "<text>"        Email subject (default: first line of message)
    --title "<text>"          HTML title/heading (optional)
    --config-file <path>      Path to config.json (optional)
    --recipients-file <path>  Path to recipients.json (optional)
    --plain-text              Also include plain text version
    --dry-run                 Render HTML without sending (prints to stdout)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Add scripts directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from config import ConfigError, load_config
from mailer import send_html_email
from markdown_renderer import render_markdown_to_html


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Send markdown content as styled HTML email",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--message-file",
        type=str,
        help="Read message content from file",
    )
    parser.add_argument(
        "--message",
        type=str,
        help="Message content as string",
    )
    parser.add_argument(
        "--subject",
        type=str,
        default="",
        help="Email subject",
    )
    parser.add_argument(
        "--title",
        type=str,
        default="",
        help="HTML title/heading",
    )
    parser.add_argument(
        "--config-file",
        type=str,
        help="Path to config.json",
    )
    parser.add_argument(
        "--recipients-file",
        type=str,
        help="Path to recipients.json",
    )
    parser.add_argument(
        "--plain-text",
        action="store_true",
        help="Include plain text fallback",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Render HTML without sending",
    )

    args = parser.parse_args()

    # Get message content
    if args.message_file:
        try:
            with open(args.message_file, "r", encoding="utf-8") as f:
                message = f.read()
        except FileNotFoundError:
            print(f"Error: File not found: {args.message_file}", file=sys.stderr)
            return 1
        except IOError as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            return 1
    elif args.message:
        message = args.message
    else:
        print("Error: Either --message-file or --message is required", file=sys.stderr)
        return 1

    if not message.strip():
        print("Error: Message is empty", file=sys.stderr)
        return 1

    # Determine subject
    subject = args.subject
    if not subject:
        # Use first non-empty line as subject
        for line in message.strip().split("\n"):
            line = line.strip()
            if line and not line.startswith("#"):
                # Strip markdown formatting for subject
                subject = line[:100]
                break
        if not subject:
            subject = "Notification"

    # Dry run mode: just render and print (no signature)
    if args.dry_run:
        html = render_markdown_to_html(
            message,
            title=args.title or None,
        )
        print(html)
        return 0

    # Load configuration from JSON files
    try:
        config = load_config(
            config_file=args.config_file,
            recipients_file=args.recipients_file,
        )
    except ConfigError as e:
        print(f"Configuration error:\n{e}", file=sys.stderr)
        return 1

    # Check length - DO NOT truncate, require multi-part send instead
    if len(message) > config.max_body_chars:
        print(f"Error: Content too long ({len(message)} chars > {config.max_body_chars} limit)", file=sys.stderr)
        print("Please split the content into parts and send multiple emails.", file=sys.stderr)
        print("Example: Use [Part 1/N], [Part 2/N] in subject lines.", file=sys.stderr)
        return 1

    # Prepare signature if enabled
    sig_md = None
    sig_html = None
    if config.signature.enabled:
        sig_md = config.signature.content
        sig_html = config.signature.html

    # Render HTML with signature
    html_content = render_markdown_to_html(
        message,
        title=args.title or None,
        signature_markdown=sig_md,
        signature_html=sig_html,
    )

    # Prepare plain text with signature
    text_content = None
    if args.plain_text:
        text_content = message
        if config.signature.enabled and config.signature.content:
            text_content += f"\n\n---\n{config.signature.content}"

    # Send
    try:
        send_html_email(
            config=config,
            subject=subject,
            html_content=html_content,
            text_content=text_content,
        )

        # Show success message
        recipients_display = ", ".join(config.recipients.to)
        if config.recipients.cc:
            recipients_display += f" (CC: {', '.join(config.recipients.cc)})"
        if config.recipients.bcc:
            recipients_display += " (+BCC)"

        print(f"✓ Email sent to: {recipients_display}")
        return 0
    except Exception as e:
        print(f"Error sending email: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
