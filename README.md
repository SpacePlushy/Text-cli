# Anonymous SMS CLI Tool

A command-line interface for sending SMS messages via TextNow with support for managing multiple phone numbers for privacy and easy number rotation.

## Features

- **Send SMS** to any US/Canadian phone number
- **Manage Multiple Numbers** - create, list, switch, and delete TextNow numbers
- **Easy Number Switching** for different conversations
- **Number Aliasing** - nickname numbers for easy reference
- **Interactive Mode** for multi-message conversations
- **Secure Credential Storage** - credentials stored encoded (supports environment variables)
- **Message History** retrieval per number
- **Inbox Checking** for replies

## Installation

### From Source

```bash
git clone <repository-url>
cd anon-sms-cli
pip install -e .
```

### Using pip (when published)

```bash
pip install anonsms-cli
```

## Quick Start

### 1. Configure Credentials

```bash
anonsms configure
```

You'll be prompted for:
- TextNow username/email
- TextNow password (SID cookie)

**Note:** For better security, use environment variables:
```bash
export TEXTNOW_USER="your_username"
export TEXTNOW_PASS="your_sid_cookie"
```

### 2. Verify Your Numbers

```bash
anonsms numbers list
```

### 3. Send Your First Message

```bash
anonsms send +14805551234 "Hello from CLI!"
```

## Usage Guide

### Sending Messages

**Basic send (uses default number):**
```bash
anonsms send +14805551234 "Your message here"
```

**Send from specific number:**
```bash
anonsms send --from +14805553333 +14805551234 "Message text"
```

**Send using alias:**
```bash
anonsms send --from burner1 +14805551234 "Message text"
```

**Read message from stdin:**
```bash
echo "Long message text" | anonsms send +14805551234
```

**Quiet mode (for scripts):**
```bash
anonsms --quiet send +14805551234 "Automated alert"
```

### Number Management

**List all your numbers:**
```bash
anonsms numbers list
```

Output example:
```
Available Numbers:
------------------------------------------------------------
* +1 (480) 555-1234  [default, alias: main]
    Created: 2025-01-15
    Last used: 2025-01-20

  +1 (602) 555-5678  [alias: work]
    Created: 2025-01-18
    Last used: 2025-01-19

------------------------------------------------------------
Total: 2 number(s)
```

**Add a new number:**
```bash
# Auto-detect from TextNow account
anonsms numbers add

# Or specify manually
anonsms numbers add +14805553333

# Add with alias
anonsms numbers add +14805553333 --alias burner1
```

**Set an alias for a number:**
```bash
anonsms numbers alias +14805553333 burner1
```

**Set default number:**
```bash
anonsms numbers set-default +14805553333
# or use alias
anonsms numbers set-default burner1
```

**Remove a number:**
```bash
anonsms numbers remove +14805553333
# or use alias
anonsms numbers remove burner1

# Skip confirmation
anonsms numbers remove burner1 --force
```

### Checking Inbox

**Check all messages:**
```bash
anonsms inbox
```

**Check messages for specific number:**
```bash
anonsms inbox --from burner1
```

**Limit number of messages:**
```bash
anonsms inbox --limit 10
```

### Interactive Mode

Start a conversation session:
```bash
anonsms interactive +14805551234
# or with specific sending number
anonsms interactive --from work +14805551234
```

In interactive mode:
- Type message and press Enter to send
- Type `inbox` to check recent messages
- Type `quit` or `exit` to end session

## Configuration

Configuration is stored in `~/.anonsms/config.json`

### Structure

```json
{
  "credentials": {
    "username": "your_textnow_username",
    "password": "encoded_password"
  },
  "numbers": {
    "default": "+14805551234",
    "list": [...]
  },
  "settings": {
    "retry_attempts": 3,
    "timeout": 30,
    "confirm_number_removal": true
  },
  "behavior": {
    "confirm_send": false,
    "show_timestamps": true
  }
}
```

### Custom Config Location

```bash
anonsms --config /path/to/config.json send +14805551234 "Message"
```

## Security

### Credential Storage

- Passwords are base64 encoded (NOT encrypted) in config file
- Config file has restrictive permissions (0600)
- **Recommended:** Use environment variables for credentials:
  ```bash
  export TEXTNOW_USER="your_username"
  export TEXTNOW_PASS="your_sid_cookie"
  ```

### Best Practices

1. **Never commit config files** to version control (included in .gitignore)
2. **Use environment variables** in production/scripts
3. **Rotate numbers regularly** for anonymity
4. **Be aware of TextNow ToS** - use responsibly
5. **Limit access** to config directory

See [SECURITY.md](SECURITY.md) for detailed security guidelines.

## Getting Your TextNow SID Cookie

1. Log into TextNow on your web browser
2. Open Developer Tools (F12)
3. Go to Application/Storage → Cookies
4. Find the cookie named `connect.sid`
5. Copy the value - this is your SID cookie/password

## Exit Codes

- `0` - Success
- `1` - General error
- `2` - Authentication error
- `3` - Network error
- `4` - Invalid input
- `5` - Number management error

## Troubleshooting

### "Not configured" error
Run `anonsms configure` to set up credentials.

### "Number or alias not found"
Run `anonsms numbers list` to see available numbers.

### Authentication fails
1. Verify your credentials
2. Check if your SID cookie is still valid
3. Try logging into TextNow website
4. Re-run `anonsms configure`

### Cannot remove number
You must have at least one number. Add another number first.

## Known Limitations

- TextNow may limit how many numbers one account can have
- Numbers may expire if unused for extended periods
- Area code availability varies by region
- Frequent number changes may trigger account review

## Development

### Running from Source

```bash
# Clone repository
git clone <repository-url>
cd anon-sms-cli

# Install in development mode
pip install -e .

# Run
anonsms --help
```

### Project Structure

```
anon-sms-cli/
├── anonsms/
│   ├── __init__.py
│   ├── cli.py          # CLI interface
│   ├── client.py       # TextNow wrapper
│   ├── config.py       # Config management
│   ├── numbers.py      # Number management
│   └── utils.py        # Helpers
├── config.example.json  # Example config
├── requirements.txt
├── setup.py
├── README.md
└── SECURITY.md
```

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Disclaimer

This tool is for educational and legitimate use only. Users are responsible for complying with:
- TextNow Terms of Service
- Applicable telecommunications laws
- Privacy regulations
- Anti-spam regulations

The authors assume no liability for misuse of this tool.

## Support

- **Issues:** Open an issue on GitHub
- **Documentation:** See this README and SECURITY.md
- **Questions:** Check existing issues or open a new one

## Roadmap

- [ ] MMS support (if PyTextNow adds support)
- [ ] Message templates
- [ ] Scheduled sending
- [ ] Message history export
- [ ] Contact list management
- [ ] Automatic number rotation strategies
- [ ] Web interface
- [ ] Multi-provider support (Twilio, etc.)

## Acknowledgments

- Built on [PyTextNow](https://github.com/leogomezz4t/PyTextNow)
- Inspired by the need for privacy in SMS communications