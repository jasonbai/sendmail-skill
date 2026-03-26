---
name: sendmail
description: |
  Send markdown content as beautifully formatted HTML emails. Use this skill when the user wants to:
  - Send the current conversation/response as an email
  - Email a report, summary, or any markdown content
  - Set up automatic email notifications for agent responses
  - Configure email recipients (to/cc/bcc)

  Trigger phrases: "send email", "email this", "send as email", "邮件发送", "发邮件", "发送报告", "通知我"
allowed-tools:
  - Read
  - Bash
  - Write
---

# Sendmail Skill

Send beautifully formatted HTML emails from markdown content with a clean, GitHub-inspired style.

## ⚠️ CRITICAL: Content Integrity Rules

**YOU MUST NOT modify, summarize, or alter the original content meaning when sending emails.**

1. **Preserve Original Content**: The content must be sent exactly as provided. No summarization, no rewriting, no compression of ideas.
2. **No Meaning Changes**: Do not rephrase, condense, or interpret the content. Keep the original wording and structure.
3. **Long Content Handling**: If the content exceeds `max_body_chars` (default 50,000 characters), use **subagents to send in parts**:
   - Split the content at natural boundaries (paragraphs, sections)
   - Use multiple email sends with "[Part 1/N]" in subject
   - Never truncate meaning to fit limits

```
# Example: Long content splitting
Part 1: Send first ~45,000 chars → subject "[Part 1/3] Report"
Part 2: Send next ~45,000 chars → subject "[Part 2/3] Report"
Part 3: Send remaining content → subject "[Part 3/3] Report"
```

4. **Format Preservation**: Keep all markdown formatting, code blocks, tables, and links intact.

## When to Use

- User explicitly asks to send content as email
- User wants to email a summary, report, or response
- User mentions email notification preferences
- Project rules require emailing certain outputs

## Configuration

This skill uses **JSON configuration files** for easy setup. There are two files:

### 1. config.json (SMTP Settings)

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
    "name": "Claude Agent"
  },
  "subject_prefix": "[Agent] ",
  "max_body_chars": 50000,
  "debug": false
}
```

### 2. recipients.json (To/CC/BCC Lists)

```json
{
  "to": ["recipient1@example.com", "recipient2@example.com"],
  "cc": ["manager@example.com"],
  "bcc": []
}
```

### Config File Locations

Files are searched in this order:
1. `./sendmail-config.json` / `./sendmail-recipients.json` (current directory)
2. `~/.sendmail/config.json` / `~/.sendmail/recipients.json` (home directory)
3. `<skill-dir>/config.json` / `<skill-dir>/recipients.json` (bundled with skill)

### Common SMTP Providers

| Provider | Host | Security | Port |
|----------|------|----------|------|
| QQ Mail | smtp.qq.com | starttls | 587 |
| Gmail | smtp.gmail.com | starttls | 587 |
| Outlook | smtp.office365.com | starttls | 587 |
| 163 Mail | smtp.163.com | ssl | 465 |

> **Note:** QQ/163/Gmail require authorization codes (app passwords), not login passwords.

## Standard Workflow

### Manual Send (User Requests Email)

1. **Prepare content**: Get the exact markdown content - DO NOT summarize or modify
2. **Check length**: If content > 45,000 chars, plan for multi-part send
3. **Save to temp file**: Write content to a temporary file
4. **Send**: Run the send script

```bash
# Save content
cat > /tmp/sendmail_content.md << 'EOF'
# Your Report
Content here...
EOF

# Send
python3 <skill-dir>/scripts/send_email.py --message-file /tmp/sendmail_content.md --subject "Report"
```

### Long Content - Multi-Part Send

When content exceeds `max_body_chars` (50,000), split and send in parts:

```bash
# Calculate parts needed
TOTAL_CHARS=$(wc -c < /tmp/long_content.md)
PART_SIZE=45000
PARTS=$(( (TOTAL_CHARS + PART_SIZE - 1) / PART_SIZE ))

# Split at paragraph boundaries (not mid-sentence)
# Then send each part:
python3 <skill-dir>/scripts/send_email.py \
  --message-file /tmp/part1.md \
  --subject "[Part 1/${PARTS}] Long Report"

python3 <skill-dir>/scripts/send_email.py \
  --message-file /tmp/part2.md \
  --subject "[Part 2/${PARTS}] Long Report"
```

**Use Subagents for parallel sending when content is already split.**

### Automatic Notification (Send Final Response)

When configured for automatic notifications:

1. Complete drafting the final response
2. Save the **exact, unmodified** response to a temp file
3. Run the send script
4. Output the same content to the user

```bash
python3 <skill-dir>/scripts/send_email.py \
  --message-file "$TMPFILE" \
  --subject "Agent Response"
```

## Command Options

| Option | Description |
|--------|-------------|
| `--message-file <path>` | Read content from file |
| `--message "<text>"` | Content as string |
| `--subject "<text>"` | Email subject |
| `--title "<text>"` | HTML heading |
| `--config-file <path>` | Custom config.json path |
| `--recipients-file <path>` | Custom recipients.json path |
| `--plain-text` | Include plain text fallback |
| `--dry-run` | Render HTML without sending |

## Email Styling

Markdown is converted to styled HTML with:
- Clean GitHub-inspired typography
- Formatted code blocks
- Styled tables
- Proper heading hierarchy
- Blockquotes, lists, links

## First-Time Setup Checklist

Before using this skill, verify:

1. [ ] Edit `config.json` with your SMTP settings
2. [ ] Edit `recipients.json` with recipient emails
3. [ ] Test with `--dry-run` to preview
4. [ ] Send a test email

## Examples

**Send from file:**
```bash
python3 /path/to/sendmail-skill/scripts/send_email.py \
  --message-file report.md \
  --subject "Weekly Report"
```

**Send inline message:**
```bash
python3 /path/to/sendmail-skill/scripts/send_email.py \
  --message "## Done\n\nTask completed successfully." \
  --subject "Task Notification"
```

**Preview without sending:**
```bash
python3 /path/to/sendmail-skill/scripts/send_email.py \
  --message-file report.md \
  --dry-run > preview.html
```

## References

- `references/smtp-config.md` - Detailed SMTP configuration guide
