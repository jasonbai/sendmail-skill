#!/usr/bin/env python3
"""Markdown to HTML renderer with beautiful styling."""

from __future__ import annotations

import re
from typing import Optional


# Minimalist GitHub-inspired CSS styles
EMAIL_STYLES = """
<style>
  /* Base styles */
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif;
    font-size: 16px;
    line-height: 1.6;
    color: #24292f;
    max-width: 800px;
    margin: 0 auto;
    padding: 24px;
    background-color: #ffffff;
  }

  /* Typography */
  h1, h2, h3, h4, h5, h6 {
    margin-top: 24px;
    margin-bottom: 16px;
    font-weight: 600;
    line-height: 1.25;
  }
  h1 { font-size: 2em; border-bottom: 1px solid #d0d7de; padding-bottom: .3em; }
  h2 { font-size: 1.5em; border-bottom: 1px solid #d0d7de; padding-bottom: .3em; }
  h3 { font-size: 1.25em; }
  h4 { font-size: 1em; }

  /* Paragraphs and lists */
  p { margin: 0 0 16px; }
  ul, ol { margin: 0 0 16px; padding-left: 2em; }
  li { margin: 4px 0; }
  li + li { margin-top: 4px; }

  /* Code blocks */
  code {
    font-family: ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace;
    font-size: 85%;
    background-color: rgba(175, 184, 193, 0.2);
    padding: 0.2em 0.4em;
    border-radius: 6px;
  }

  pre {
    font-family: ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace;
    font-size: 85%;
    background-color: #f6f8fa;
    border-radius: 6px;
    padding: 16px;
    overflow-x: auto;
    margin: 0 0 16px;
    border: 1px solid #d0d7de;
  }

  pre code {
    background-color: transparent;
    padding: 0;
    border-radius: 0;
    font-size: 100%;
  }

  /* Blockquotes */
  blockquote {
    margin: 0 0 16px;
    padding: 0 1em;
    color: #57606a;
    border-left: 0.25em solid #d0d7de;
  }
  blockquote p { margin: 0; }

  /* Tables */
  table {
    border-collapse: collapse;
    margin: 0 0 16px;
    width: 100%;
    display: block;
    overflow-x: auto;
  }
  th, td {
    padding: 8px 13px;
    border: 1px solid #d0d7de;
    text-align: left;
  }
  th {
    background-color: #f6f8fa;
    font-weight: 600;
  }
  tr:nth-child(even) {
    background-color: #f6f8fa;
  }

  /* Links */
  a {
    color: #0969da;
    text-decoration: none;
  }
  a:hover { text-decoration: underline; }

  /* Horizontal rule */
  hr {
    height: 0.25em;
    padding: 0;
    margin: 24px 0;
    background-color: #d0d7de;
    border: 0;
  }

  /* Images */
  img {
    max-width: 100%;
    height: auto;
    border-radius: 6px;
  }

  /* Syntax highlighting (basic) */
  .highlight .k { color: #cf222e; } /* Keyword */
  .highlight .s { color: #0a3069; } /* String */
  .highlight .c { color: #57606a; font-style: italic; } /* Comment */
  .highlight .n { color: #24292f; } /* Name */
  .highlight .nf { color: #8250df; } /* Function */
  .highlight .nb { color: #0550ae; } /* Builtin */
  .highlight .m { color: #0550ae; } /* Number */
</style>
"""


def render_markdown_to_html(
    markdown_text: str,
    title: Optional[str] = None,
    include_styles: bool = True,
    signature_markdown: Optional[str] = None,
    signature_html: Optional[str] = None,
) -> str:
    """
    Convert markdown text to styled HTML email content.

    Args:
        markdown_text: The markdown content to convert
        title: Optional title for the email
        include_styles: Whether to include inline CSS styles
        signature_markdown: Signature content in markdown (will be converted to HTML)
        signature_html: Pre-rendered signature HTML (takes precedence over signature_markdown)

    Returns:
        HTML string ready for email
    """
    # Try to use the markdown library if available
    try:
        import markdown
        html_body = markdown.markdown(
            markdown_text,
            extensions=[
                "tables",
                "fenced_code",
                "codehilite",
                "toc",
                "nl2br",
            ],
        )

        # Convert signature if provided
        if signature_markdown and not signature_html:
            signature_html = markdown.markdown(
                signature_markdown,
                extensions=["nl2br"],
            )
    except ImportError:
        # Fallback to basic markdown conversion
        html_body = _basic_markdown_to_html(markdown_text)

        # Convert signature using basic converter
        if signature_markdown and not signature_html:
            signature_html = _basic_markdown_to_html(signature_markdown)

    # Build complete HTML document
    html_parts = ["<!DOCTYPE html>", "<html>", "<head>", '<meta charset="utf-8">']

    if include_styles:
        html_parts.append(EMAIL_STYLES)

    if title:
        html_parts.append(f"<title>{_escape_html(title)}</title>")

    html_parts.extend([
        "</head>",
        "<body>",
    ])

    if title:
        html_parts.append(f"<h1>{_escape_html(title)}</h1>")

    html_parts.append(html_body)

    # Add signature if provided
    if signature_html:
        html_parts.append('<div class="signature" style="margin-top: 32px; padding-top: 16px; border-top: 1px solid #d0d7de; color: #57606a;">')
        html_parts.append(signature_html)
        html_parts.append('</div>')

    html_parts.extend([
        "</body>",
        "</html>",
    ])

    return "\n".join(html_parts)


def _basic_markdown_to_html(text: str) -> str:
    """
    Basic markdown to HTML conversion without external dependencies.
    Handles common markdown elements.
    """
    html = text

    # Escape HTML entities first
    html = _escape_html(html)

    # Code blocks (must be before inline code)
    html = re.sub(
        r'```(\w*)\n(.*?)```',
        r'<pre><code class="\1">\2</code></pre>',
        html,
        flags=re.DOTALL
    )

    # Inline code
    html = re.sub(r'`([^`]+)`', r'<code>\1</code>', html)

    # Headers
    html = re.sub(r'^###### (.+)$', r'<h6>\1</h6>', html, flags=re.MULTILINE)
    html = re.sub(r'^##### (.+)$', r'<h5>\1</h5>', html, flags=re.MULTILINE)
    html = re.sub(r'^#### (.+)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
    html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)

    # Bold and italic
    html = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', html)
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    html = re.sub(r'___(.+?)___', r'<strong><em>\1</em></strong>', html)
    html = re.sub(r'__(.+?)__', r'<strong>\1</strong>', html)
    html = re.sub(r'_(.+?)_', r'<em>\1</em>', html)

    # Links
    html = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', html)

    # Blockquotes
    html = re.sub(r'^> (.+)$', r'<blockquote>\1</blockquote>', html, flags=re.MULTILINE)

    # Horizontal rules
    html = re.sub(r'^---$', r'<hr>', html, flags=re.MULTILINE)
    html = re.sub(r'^\*\*\*$', r'<hr>', html, flags=re.MULTILINE)

    # Unordered lists (basic)
    html = re.sub(r'^- (.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)
    html = re.sub(r'^\* (.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)

    # Ordered lists (basic)
    html = re.sub(r'^\d+\. (.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)

    # Paragraphs (lines separated by blank lines)
    paragraphs = html.split('\n\n')
    processed = []
    for p in paragraphs:
        p = p.strip()
        if not p:
            continue
        # Don't wrap if already block element
        if re.match(r'^<(h[1-6]|p|ul|ol|li|blockquote|pre|hr|table)', p):
            processed.append(p)
        else:
            # Convert single newlines to <br>
            p = p.replace('\n', '<br>\n')
            processed.append(f'<p>{p}</p>')

    html = '\n\n'.join(processed)

    # Wrap consecutive <li> in <ul>
    html = re.sub(r'(<li>.*?</li>\n?)+', lambda m: f'<ul>\n{m.group(0)}</ul>\n', html)

    return html


def _escape_html(text: str) -> str:
    """Escape HTML special characters."""
    replacements = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text
