# Anonymous SMS CLI

A powerful command-line interface tool for sending SMS messages via TextNow with support for managing multiple phone numbers. Perfect for developers who need privacy, number rotation, and scriptable SMS capabilities.

## Features

- Send SMS messages from the command line
- Manage multiple TextNow phone numbers
- Easy number switching and rotation
- Number aliasing (nicknames) for quick reference
- Interactive messaging sessions
- Secure credential storage (encrypted)
- Message history and inbox checking
- Quiet mode for scripting
- Cross-platform support (Linux, macOS, Windows)

## Installation

### From Source

```bash
git clone https://github.com/yourusername/anon-sms-cli.git
cd anon-sms-cli
pip install -e .
```

### Using pip (once published)

```bash
pip install anonsms-cli
```

## Quick Start

### 1. Initial Setup

First, configure your TextNow credentials:

```bash
anonsms configure
```

This will guide you through:
1. Extracting your TextNow session cookie from your browser
2. Saving your credentials securely
3. Syncing your existing TextNow numbers

### 2. Verify Your Numbers

```bash
anonsms numbers list
```

Output:
```
Available Numbers:
--------------------------------------------------------------------------------
* +1 (480) 555-1234  [default] (alias: main) [Last used: 2025-01-20 10:30:00]
  +1 (602) 555-5678  (alias: work) [Last used: 2025-01-19 15:20:00]
--------------------------------------------------------------------------------
Total: 2 number(s)
```

### 3. Send Your First Message

```bash
anonsms send +14805551234 "Hello from Anonymous SMS CLI!"
```

## Usage

### Sending Messages

**Basic send:**
```bash
anonsms send +14805551234 "Your message here"
```

**Send from specific number:**
```bash
anonsms send --from +16025555678 +14805551234 "Using different number"
```

**Send using alias:**
```bash
anonsms send --from work +14805551234 "Using work number"
```

**Send from stdin (for piping):**
```bash
echo "Automated alert" | anonsms send +14805551234
```

**Quiet mode (for scripts):**
```bash
anonsms --quiet send +14805551234 "No output"
```

### Managing Numbers

**List all numbers:**
```bash
anonsms numbers list
```

**Add a number manually:**
```bash
anonsms numbers add +14805553333
anonsms numbers add +14805553333 --alias burner1
anonsms numbers add +14805553333 --alias burner1 --default
```

**Remove a number:**
```bash
anonsms numbers remove +14805553333
anonsms numbers remove burner1
anonsms numbers remove burner1 --force  # Skip confirmation
```

**Set default number:**
```bash
anonsms numbers set-default +14805553333
anonsms numbers set-default burner1
```

**Set/change alias:**
```bash
anonsms numbers alias +14805553333 newname
anonsms numbers alias oldname newname
```

**Sync with TextNow:**
```bash
anonsms numbers sync
```

**Get number info:**
```bash
anonsms numbers info burner1
```

### Interactive Mode

Start an interactive messaging session:

```bash
anonsms interactive +14805551234
anonsms interactive --from work +14805551234
```

In interactive mode:
- Type messages and press Enter to send
- Type `exit`, `quit`, or `q` to quit
- Press `Ctrl+C` to exit

### Checking Inbox

**View recent messages:**
```bash
anonsms inbox
anonsms inbox --limit 20
anonsms inbox --from +14805551234
```

## Configuration

Configuration is stored in `~/.anonsms/config.json`

### Manual Configuration

You can edit settings directly in the config file:

```json
{
  "credentials": {
    "username": "your_email@example.com",
    "password": "encrypted_cookie_value",
    "encrypted": true
  },
  "numbers": {
    "default": "+14805551234",
    "list": [
      {
        "number": "+14805551234",
        "alias": "main",
        "created": "2025-01-15T10:00:00",
        "last_used": "2025-01-20T10:30:00"
      }
    ]
  },
  "settings": {
    "retry_attempts": 3,
    "timeout": 30,
    "confirm_number_removal": true,
    "confirm_send": false,
    "show_timestamps": true
  }
}
```

### Environment Variables

You can also use environment variables (takes precedence over config file):

```bash
export TEXTNOW_USER="your_email@example.com"
export TEXTNOW_PASS="your_sid_cookie"
anonsms send +14805551234 "Using env vars"
```

## Authentication

This tool uses cookie-based authentication with TextNow. Here's how to get your credentials:

1. Open your browser and go to https://www.textnow.com
2. Log in to your TextNow account
3. Open Developer Tools (F12 or Ctrl+Shift+I)
4. Go to the 'Application' or 'Storage' tab
5. Find 'Cookies' → 'https://www.textnow.com'
6. Look for the cookie named 'connect.sid'
7. Copy the entire value

The cookie value typically looks like: `s%3A[long string]`

**Important:** Keep this cookie secret! Anyone with it can access your TextNow account.

## Security Best Practices

- Never commit your config file to version control
- Use environment variables in CI/CD environments
- Rotate your TextNow password periodically (requires new cookie)
- Use the encrypted storage option (enabled by default)
- Limit file permissions on config directory (`chmod 700 ~/.anonsms`)
- See [SECURITY.md](SECURITY.md) for detailed security information

## Use Cases

### Automated Alerts

```bash
#!/bin/bash
# Send alert when disk usage is high
USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ $USAGE -gt 80 ]; then
    anonsms --quiet send +14805551234 "Alert: Disk usage is ${USAGE}%"
fi
```

### Notification System

```bash
# Send notification when long-running process completes
./long_running_script.sh && anonsms send +14805551234 "Process completed!"
```

### Number Rotation

```bash
# Rotate through different numbers for different recipients
anonsms send --from number1 +14801111111 "Message 1"
anonsms send --from number2 +14802222222 "Message 2"
anonsms send --from number3 +14803333333 "Message 3"
```

## Troubleshooting

### Authentication Errors

If you get authentication errors:
1. Verify your cookie is still valid (they expire)
2. Extract a fresh cookie from your browser
3. Run `anonsms configure` again

### Number Not Found

If you get "number not found" errors:
1. Run `anonsms numbers list` to see available numbers
2. Verify the alias is correct (case-sensitive)
3. Run `anonsms numbers sync` to sync with TextNow

### Connection Errors

If you get connection errors:
- Check your internet connection
- Verify TextNow service is up
- Try again (the tool has automatic retry logic)

### Rate Limiting

TextNow may rate-limit excessive sending:
- Space out your messages
- Don't send too many messages in a short time
- Use different numbers to spread the load

## Limitations

- TextNow account required
- Subject to TextNow's terms of service
- US/Canada phone numbers only
- Cookie-based auth expires periodically
- Number management via API may be limited (some operations require web interface)

## Exit Codes

- `0` - Success
- `1` - General error
- `2` - Authentication error
- `3` - Network error
- `4` - Invalid input
- `5` - Number management error

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Disclaimer

This tool is for educational and legitimate use only. Users are responsible for complying with TextNow's Terms of Service and all applicable laws. The authors are not responsible for misuse of this tool.

**Use responsibly and ethically.**

## Support

- Report bugs: [GitHub Issues](https://github.com/yourusername/anon-sms-cli/issues)
- Documentation: [GitHub Wiki](https://github.com/yourusername/anon-sms-cli/wiki)

## Roadmap

Future enhancements:
- [ ] MMS support (if PyTextNow adds support)
- [ ] Message templates
- [ ] Contact list management
- [ ] Scheduled sending
- [ ] Message export/backup
- [ ] Automatic number rotation strategies
- [ ] Web interface
- [ ] Multiple provider support (Twilio, etc.)

## Acknowledgments

- Built with [PyTextNow](https://github.com/leogomezz4t/PyTextNow)
- CLI powered by [Click](https://click.palletsprojects.com/)
- Encryption via [cryptography](https://cryptography.io/)

---

Made with ❤️ for developers who value privacy and automation.
