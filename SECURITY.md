# Security Guidelines

## Overview

The Anonymous SMS CLI tool handles sensitive credentials and personal communication data. This document outlines security best practices for using the tool safely.

## Credential Security

### TextNow Session Cookie

Your TextNow session cookie (`connect.sid`) is equivalent to your password. Anyone with access to this cookie can:
- Send messages from your TextNow numbers
- Read your messages
- Manage your TextNow account

**CRITICAL: Treat your session cookie like a password!**

### Best Practices for Credential Storage

1. **Never commit credentials to version control**
   ```bash
   # Add to .gitignore
   .anonsms/
   config.json
   *.key
   ```

2. **Use encrypted storage (default)**
   - The tool encrypts your cookie by default
   - Encryption key stored in `~/.anonsms/.key`
   - Key file has restrictive permissions (600)

3. **Use environment variables in shared/CI environments**
   ```bash
   export TEXTNOW_USER="your_email@example.com"
   export TEXTNOW_PASS="your_sid_cookie"
   ```

4. **Limit file permissions**
   ```bash
   chmod 700 ~/.anonsms
   chmod 600 ~/.anonsms/config.json
   chmod 600 ~/.anonsms/.key
   ```

5. **Rotate credentials regularly**
   - Change your TextNow password periodically
   - Extract a fresh session cookie after password changes
   - Old cookies become invalid automatically

## Configuration File Security

### Default Location
- Config stored at: `~/.anonsms/config.json`
- Encryption key at: `~/.anonsms/.key`

### What's Stored
```json
{
  "credentials": {
    "username": "your_email@example.com",
    "password": "encrypted_value",  // Your SID cookie (encrypted)
    "encrypted": true
  },
  "numbers": {
    "default": "+14805551234",
    "list": [...]  // Your phone numbers and aliases
  }
}
```

### Permissions
- Directory: `700` (rwx------)
- Config file: `600` (rw-------)
- Key file: `600` (rw-------)

The tool automatically sets these permissions on Unix-like systems (Linux, macOS).

## Number Privacy

### Managing Multiple Numbers

Using multiple numbers provides privacy benefits:

1. **Separation of contexts**
   - Use different numbers for different purposes
   - Alias them for easy reference (e.g., "work", "personal")

2. **Number rotation**
   - Regularly change which number you use
   - Remove old numbers when no longer needed

3. **Limit exposure**
   - Don't reuse numbers across contexts
   - Consider each number disposable

### Risks

- **Number recycling**: Released TextNow numbers may be reassigned to others
- **Message history**: TextNow retains message history server-side
- **Account linking**: All numbers linked to your TextNow account

## Authentication Security

### Cookie Extraction Safety

When extracting your session cookie:

1. **Use a private browsing session** (recommended)
2. **Log out of TextNow on public computers after extracting cookie**
3. **Don't share screenshots** of your Developer Tools with cookie visible
4. **Close Developer Tools** after extracting cookie

### Cookie Expiration

- TextNow session cookies expire periodically
- You'll need to extract a fresh cookie when expired
- The tool will show authentication errors when cookie is invalid

### Signs of Compromised Credentials

If you notice:
- Messages you didn't send
- Numbers added/removed without your action
- Account login from unfamiliar locations

**Immediately:**
1. Change your TextNow password
2. Log out all sessions on TextNow website
3. Extract a fresh cookie and reconfigure the tool
4. Check your TextNow message history for suspicious activity

## Environment Security

### CI/CD Pipelines

If using this tool in CI/CD:

1. **Store credentials as secrets** (GitHub Secrets, GitLab CI Variables, etc.)
2. **Never log credentials** in build output
3. **Use short-lived credentials** where possible
4. **Limit access** to systems with credentials
5. **Use quiet mode** to reduce output leakage
   ```bash
   anonsms --quiet send +1234567890 "Alert"
   ```

### Shared Systems

If using on shared systems:

1. **Don't use the default config location**
   ```bash
   anonsms --config /secure/path/config.json send ...
   ```

2. **Clear config after use**
   ```bash
   rm -rf ~/.anonsms
   ```

3. **Consider using environment variables only**
   ```bash
   TEXTNOW_USER=... TEXTNOW_PASS=... anonsms send ...
   unset TEXTNOW_USER TEXTNOW_PASS
   ```

## Network Security

### HTTPS

- All TextNow API communication uses HTTPS
- The tool doesn't store or log network traffic
- Be cautious on untrusted networks (use VPN if concerned)

### Proxy Support

If you need to use a proxy:
```bash
export HTTPS_PROXY=http://proxy.example.com:8080
anonsms send ...
```

## Legal and Ethical Considerations

### Terms of Service

- You must comply with TextNow's Terms of Service
- Automated/bulk messaging may violate ToS
- Account suspension/termination is possible

### Legitimate Uses

This tool is designed for:
- Personal automation
- Development/testing
- Legitimate business notifications
- Privacy-conscious communication

### Prohibited Uses

**DO NOT use this tool for:**
- Spam or unsolicited messages
- Harassment or threats
- Fraud or impersonation
- Illegal activities
- Violating TextNow ToS

## Data Privacy

### What the Tool Stores Locally

- TextNow credentials (encrypted)
- Phone numbers and aliases
- Configuration settings
- **NO message content or history**

### What's Sent to TextNow

- Your session cookie (for authentication)
- Phone numbers (sender and recipient)
- Message content
- Standard HTTP headers

### Third-Party Access

- The tool doesn't send data to any third parties
- All communication is directly with TextNow servers
- Open source code can be audited

## Incident Response

### If Your Cookie is Compromised

1. **Immediately change your TextNow password**
2. **Log out all sessions** on TextNow website
3. **Check message history** for suspicious activity
4. **Delete and recreate config**
   ```bash
   rm -rf ~/.anonsms
   anonsms configure
   ```

### If Your System is Compromised

1. **Assume credentials are compromised**
2. **Follow steps above** for cookie compromise
3. **Check for unauthorized tool usage** in command history
4. **Consider getting new TextNow numbers**

## Security Checklist

Before using the tool:

- [ ] Config directory has 700 permissions
- [ ] Config file has 600 permissions
- [ ] Encryption key file has 600 permissions
- [ ] Config directory not in version control
- [ ] .gitignore includes `.anonsms/` and `config.json`
- [ ] Using encrypted storage (default)
- [ ] Session cookie extracted securely
- [ ] Developer Tools closed after extraction
- [ ] Understand TextNow ToS implications

Regular maintenance:

- [ ] Rotate TextNow password quarterly
- [ ] Review configured numbers monthly
- [ ] Remove unused numbers
- [ ] Check for unauthorized messages
- [ ] Update tool to latest version
- [ ] Review command history for leaks

## Reporting Security Issues

If you discover a security vulnerability in this tool:

1. **DO NOT** open a public GitHub issue
2. Email security concerns to: [your-security-email]
3. Include:
   - Description of vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

We take security seriously and will respond promptly.

## Resources

- [TextNow Terms of Service](https://www.textnow.com/terms)
- [TextNow Privacy Policy](https://www.textnow.com/privacy)
- [OWASP Security Guidelines](https://owasp.org/)

## Disclaimer

This tool is provided "as is" without warranty. Users are solely responsible for:
- Securing their credentials
- Complying with applicable laws
- Following TextNow Terms of Service
- Using the tool ethically and legally

The authors are not responsible for misuse, security breaches, or ToS violations.

---

**Remember: Security is a shared responsibility. Stay vigilant and use responsibly.**
