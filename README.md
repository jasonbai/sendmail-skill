# Sendmail Skill

A Claude Code skill that sends beautifully formatted HTML emails from Markdown content.

将 Markdown 内容发送为精美 HTML 邮件的 Claude Code 技能。

## Features

- **Markdown to HTML** - Convert markdown to beautifully styled HTML emails
- **GitHub-style rendering** - Clean, modern email templates inspired by GitHub
- **Custom signatures** - Add personalized signatures to your emails
- **Flexible recipients** - Support for To, CC, and BCC lists
- **Multiple SMTP providers** - Works with QQ Mail, Gmail, 163, Outlook, and more
- **JSON configuration** - Easy setup with JSON config files
- **Content integrity** - Preserves original content without summarization or truncation
- **Long content support** - Handles large content with multi-part email sending

## Installation

### Method 1: Clone to skills directory

```bash
cd ~/.claude/skills
git clone https://github.com/yourusername/sendmail-skill.git
```

### Method 2: Download and extract

```bash
mkdir -p ~/.claude/skills
unzip sendmail-skill.skill -d ~/.claude/skills/
```

## Configuration

### 1. Configure SMTP (`config.json`)

```json
{
  "smtp": {
    "host": "smtp.qq.com",
    "port": 587,
    "security": "starttls",
    "username": "your-email@qq.com",
    "password": "your-authorization-code"
  },
  "sender": {
    "email": "your-email@qq.com",
    "name": "Your Name"
  },
  "signature": {
    "enabled": true,
    "content": "---\n\n**Best regards,**  \n**Your Name**"
  }
}
```

### 2. Configure Recipients (`recipients.json`)

```json
{
  "to": ["recipient@example.com"],
  "cc": [],
  "bcc": []
}
```

### 3. Common SMTP Providers

| Provider | Host | Security | Port |
|----------|------|----------|------|
| QQ Mail | smtp.qq.com | starttls | 587 |
| Gmail | smtp.gmail.com | starttls | 587 |
| 163 Mail | smtp.163.com | ssl | 465 |
| Outlook | smtp.office365.com | starttls | 587 |

> **Note:** QQ Mail, 163 Mail, and Gmail require authorization codes (app passwords), not login passwords.

## Usage

### In Claude Code

Once installed, you can trigger the skill by saying:

- "发送邮件" (Send email)
- "Email this to me"
- "把这段内容发邮件"

### Command Line

```bash
# Send a file
python3 scripts/send_email.py --message-file report.md --subject "Report"

# Send inline content
python3 scripts/send_email.py --message "## Task Done" --subject "Notification"

# Preview without sending
python3 scripts/send_email.py --message-file report.md --dry-run
```

### Options

| Option | Description |
|--------|-------------|
| `--message-file <path>` | Read content from file |
| `--message "<text>"` | Content as string |
| `--subject "<text>"` | Email subject |
| `--title "<text>"` | HTML heading |
| `--config-file <path>` | Custom config.json path |
| `--recipients-file <path>` | Custom recipients.json path |
| `--dry-run` | Preview HTML without sending |
| `--plain-text` | Include plain text fallback |

### Long Content Handling

When content exceeds the `max_body_chars` limit (default 50,000 characters), the skill will **not truncate** the content. Instead, it returns an error prompting you to split the content into parts:

```bash
# Split large content into parts
python3 scripts/send_email.py --message-file part1.md --subject "[Part 1/3] Long Report"
python3 scripts/send_email.py --message-file part2.md --subject "[Part 2/3] Long Report"
python3 scripts/send_email.py --message-file part3.md --subject "[Part 3/3] Long Report"
```

This ensures content integrity - no meaning is lost through automatic truncation.

## Email Styling

The skill renders markdown with beautiful GitHub-inspired styling:

- **Typography** - Clean system fonts with proper hierarchy
- **Code blocks** - Syntax highlighted with monospace font
- **Tables** - Bordered with alternating row colors
- **Blockquotes** - Subtle left border styling
- **Links** - GitHub blue color scheme

## Signature Configuration

Customize your email signature in `config.json`:

```json
{
  "signature": {
    "enabled": true,
    "content": "---\n\n**Best regards,**  \n**Your Name**  \n*[https://yoursite.com](https://yoursite.com)*"
  }
}
```

The signature supports full Markdown formatting. If you only provide `content`, it will be automatically converted to HTML.

## File Structure

```
sendmail-skill/
├── SKILL.md                    # Skill instructions for Claude
├── config.json                 # SMTP and signature configuration
├── recipients.json             # To/CC/BCC lists
├── README.md                   # This file
├── references/
│   └── smtp-config.md          # Detailed SMTP configuration guide
└── scripts/
    ├── send_email.py           # Main entry point
    ├── config.py               # Configuration loader
    ├── mailer.py               # SMTP sender
    └── markdown_renderer.py    # Markdown to HTML renderer
```

## Security Notes

- Copy `config.example.json` to local `config.json`, and `recipients.example.json` to `recipients.json`
- **Never commit** your real `config.json` or `recipients.json` with actual credentials
- Use **app passwords** instead of login passwords for email providers
- Consider using environment variables for sensitive data in production

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
