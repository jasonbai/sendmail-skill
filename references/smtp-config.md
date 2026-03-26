# SMTP Configuration Guide

## Quick Start

Edit `config.json` in the skill directory (or create one in `~/.sendmail/`):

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

## Config Fields Explained

### SMTP Settings

| Field | Required | Description |
|-------|----------|-------------|
| `smtp.host` | ✓ | SMTP server address |
| `smtp.port` | | Port number (auto-selected based on security if omitted) |
| `smtp.security` | | `starttls` (default), `ssl`, or `none` |
| `smtp.username` | ✓* | SMTP username (usually your email) |
| `smtp.password` | ✓* | SMTP password or authorization code |

*Required if your SMTP server requires authentication

### Sender Settings

| Field | Required | Description |
|-------|----------|-------------|
| `sender.email` | ✓ | Email address shown as sender |
| `sender.name` | | Display name (optional) |

### Other Settings

| Field | Default | Description |
|-------|---------|-------------|
| `subject_prefix` | `""` | Prefix added to all subjects |
| `max_body_chars` | `50000` | Maximum email body length |
| `debug` | `false` | Print SMTP debug info |

## Common Provider Examples

### QQ Mail (QQ邮箱)

```json
{
  "smtp": {
    "host": "smtp.qq.com",
    "port": 587,
    "security": "starttls",
    "username": "123456789@qq.com",
    "password": "abcdefghijklmnop"
  },
  "sender": {
    "email": "123456789@qq.com",
    "name": "我的助手"
  }
}
```

> **获取授权码**: QQ邮箱 → 设置 → 账户 → POP3/SMTP服务 → 生成授权码

### Gmail

```json
{
  "smtp": {
    "host": "smtp.gmail.com",
    "port": 587,
    "security": "starttls",
    "username": "you@gmail.com",
    "password": "your-app-password"
  },
  "sender": {
    "email": "you@gmail.com",
    "name": "Claude Agent"
  }
}
```

> **App Password**: Google Account → Security → 2-Step Verification → App passwords

### 163 Mail (网易邮箱)

```json
{
  "smtp": {
    "host": "smtp.163.com",
    "port": 465,
    "security": "ssl",
    "username": "you@163.com",
    "password": "your-authorization-code"
  },
  "sender": {
    "email": "you@163.com"
  }
}
```

> **获取授权码**: 163邮箱 → 设置 → POP3/SMTP/IMAP → 开启服务 → 获取授权码

### Outlook / Office365

```json
{
  "smtp": {
    "host": "smtp.office365.com",
    "port": 587,
    "security": "starttls",
    "username": "you@outlook.com",
    "password": "your-password"
  },
  "sender": {
    "email": "you@outlook.com"
  }
}
```

### Aliyun Mail (阿里企业邮箱)

```json
{
  "smtp": {
    "host": "smtpdm.aliyun.com",
    "port": 465,
    "security": "ssl",
    "username": "you@your-domain.com",
    "password": "your-password"
  },
  "sender": {
    "email": "you@your-domain.com"
  }
}
```

## Security Modes

| Mode | Port | Description |
|------|------|-------------|
| `starttls` | 587 | Upgrades plain connection to TLS (most common) |
| `ssl` | 465 | Encrypted from the start |
| `none` | 25 | No encryption (not recommended) |

## Recipients Configuration

Edit `recipients.json`:

```json
{
  "to": ["primary@example.com"],
  "cc": ["manager@example.com"],
  "bcc": ["archive@example.com"]
}
```

| Field | Description |
|-------|-------------|
| `to` | Primary recipients (shown in headers) |
| `cc` | Carbon copy (shown in headers) |
| `bcc` | Blind carbon copy (hidden from others) |

## File Locations

Configuration files are searched in this order:

1. **Current directory**: `./sendmail-config.json`, `./sendmail-recipients.json`
2. **Home directory**: `~/.sendmail/config.json`, `~/.sendmail/recipients.json`
3. **Skill directory**: `<skill-path>/config.json`, `<skill-path>/recipients.json`

This allows:
- Per-project configuration (current directory)
- User-wide defaults (home directory)
- Bundled defaults (skill directory)
