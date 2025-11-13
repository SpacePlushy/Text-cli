# Security Guidelines

This document outlines security best practices for using the Anonymous SMS CLI tool.

## Table of Contents

- [Credential Security](#credential-security)
- [Configuration File Security](#configuration-file-security)
- [Number Privacy](#number-privacy)
- [Communication Security](#communication-security)
- [Best Practices](#best-practices)
- [Threat Model](#threat-model)
- [Reporting Security Issues](#reporting-security-issues)

## Credential Security

### Password Storage

The tool stores TextNow credentials in one of two ways:

1. **Environment Variables (RECOMMENDED)**
   ```bash
   export TEXTNOW_USER="your_username"
   export TEXTNOW_PASS="your_sid_cookie"
   ```

   Advantages:
   - Not stored on disk
   - Can be set per-session
   - Easily integrated with secret management tools
   - No risk of accidental commits

2. **Configuration File**
   ```
   ~/.anonsms/config.json
   ```

   Important notes:
   - Password is base64 encoded (NOT encrypted)
   - File has restrictive permissions (0600)
   - Still vulnerable if system is compromised
   - Should never be committed to version control

### Getting Your SID Cookie Securely

1. Use a private/incognito browser window when extracting the SID cookie
2. Clear your browser cookies after extraction
3. Never share your SID cookie with anyone
4. Treat it as a password - rotate it regularly
5. If compromised, log out of all TextNow sessions immediately

### Credential Rotation

Rotate your credentials regularly:
- Change TextNow password monthly
- Obtain new SID cookie after password change
- Update configuration: `anonsms configure`

## Configuration File Security

### File Permissions

The config file is automatically set to mode 0600 (read/write for owner only):
```bash
# Verify permissions
ls -l ~/.anonsms/config.json
# Should show: -rw------- (0600)
```

### Backup Security

If backing up your configuration:
- **DO NOT** include config.json in public backups
- Encrypt backups containing credentials
- Use password-protected archives
- Consider excluding config entirely and re-running `anonsms configure`

### Multi-User Systems

On shared systems:
- Never leave terminal sessions unattended
- Use environment variables instead of config file
- Clear shell history: `history -c`
- Log out when finished

## Number Privacy

### Number Rotation

To maintain anonymity:
1. **Regular Rotation**: Change numbers periodically
   ```bash
   anonsms numbers add --alias new_burner
   anonsms numbers set-default new_burner
   anonsms numbers remove old_burner
   ```

2. **Context Separation**: Use different numbers for different purposes
   ```bash
   anonsms numbers add --alias personal
   anonsms numbers add --alias work
   anonsms numbers add --alias temp
   ```

3. **Limit Number Reuse**: Don't reuse numbers across different contexts

### Number Management Risks

**Risks of Released Numbers:**
- Released numbers return to TextNow's pool
- Someone else may get your old number
- Previous conversations may be accessible to new owner
- **Mitigation**: Delete sensitive conversations before releasing numbers

**Number Tracking:**
- Recipients can save your number
- Multiple uses of same number creates linkability
- TextNow logs all messages
- **Mitigation**: Rotate numbers frequently, use aliases

## Communication Security

### Message Content

The tool does NOT encrypt messages:
- Messages are sent via TextNow's standard SMS
- TextNow can read all messages
- Messages may be stored by carriers
- Government agencies can subpoena records

**Best Practices:**
- Don't send sensitive information via SMS
- Assume all messages are monitored
- Use end-to-end encrypted messaging for sensitive comms
- Be aware of legal/regulatory requirements

### Metadata

Metadata is collected:
- Sender number
- Recipient number
- Timestamp
- Message length
- TextNow account information

**Cannot be hidden:**
- SMS metadata is inherent to the protocol
- Number rotation helps limit linkability
- Complete anonymity is not possible

## Best Practices

### Operational Security (OpSec)

1. **Clean Environment**
   - Use dedicated machine or VM for sensitive operations
   - Keep system updated
   - Use antivirus/anti-malware
   - Enable full-disk encryption

2. **Network Security**
   - Use VPN when accessing TextNow
   - Avoid public WiFi for credential configuration
   - Consider Tor for additional anonymity (but check TextNow ToS)

3. **Account Security**
   - Use unique password for TextNow account
   - Enable 2FA if available
   - Monitor account for suspicious activity
   - Use dedicated email for TextNow account

4. **Access Control**
   ```bash
   # Secure home directory
   chmod 700 ~/.anonsms

   # Secure config file
   chmod 600 ~/.anonsms/config.json
   ```

### Development/Scripting

When using in scripts:
```bash
#!/bin/bash
# Use environment variables
export TEXTNOW_USER="user"
export TEXTNOW_PASS="sid_cookie"

# Use quiet mode to avoid logging sensitive data
anonsms --quiet send --from burner1 +1234567890 "Message"

# Unset after use
unset TEXTNOW_USER TEXTNOW_PASS
```

### Logging

Be aware of logging:
- Shell history logs commands (including messages)
- System logs may capture output
- Script logs may contain sensitive data

**Mitigation:**
```bash
# Don't save command to history
export HISTCONTROL=ignorespace
 anonsms send +1234567890 "Sensitive message"
# Note the leading space ^

# Or clear specific history
history -d $(history 1 | awk '{print $1}')

# Read message from file to avoid command line logging
anonsms send +1234567890 < message.txt
```

## Threat Model

### What This Tool Protects Against

✓ Linking multiple messages to your personal phone number
✓ Revealing your real phone number to recipients
✓ Easy number rotation for privacy

### What This Tool Does NOT Protect Against

✗ TextNow seeing your messages
✗ Government/legal subpoenas
✗ Sophisticated traffic analysis
✗ Endpoint compromise (keyloggers, malware)
✗ Physical device seizure
✗ Carrier-level surveillance

### Adversary Capabilities

**Low-Sophistication Adversary** (e.g., casual stalker)
- Protection: Good - Number rotation provides anonymity

**Medium-Sophistication Adversary** (e.g., private investigator)
- Protection: Fair - May correlate timing, patterns

**High-Sophistication Adversary** (e.g., law enforcement, intelligence)
- Protection: Poor - Can subpoena TextNow, correlate metadata

## Legal Considerations

### Legitimate Uses

- Protecting personal privacy
- Journalism source protection
- Whistleblowing (with proper additional measures)
- Avoiding harassment
- Testing/development
- Business communication

### Illegal/Prohibited Uses

**DO NOT use this tool for:**
- Spam or unsolicited bulk messaging
- Harassment or threats
- Impersonation or fraud
- Evading bans or restrictions
- Any illegal activity

**Consequences:**
- Account termination
- Legal action
- Criminal charges

### Terms of Service

Users must comply with:
- TextNow Terms of Service
- Telephone Consumer Protection Act (TCPA)
- CAN-SPAM Act
- State/local anti-harassment laws
- Wiretapping laws

## Reporting Security Issues

### Vulnerability Disclosure

If you find a security vulnerability:

1. **DO NOT** open a public issue
2. Email security contact (if available) or project maintainer
3. Include:
   - Description of vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

4. Allow reasonable time for fix before disclosure

### Responsible Disclosure Timeline

- Day 0: Report received
- Day 1-3: Initial response and triage
- Day 4-30: Develop and test fix
- Day 31-60: Deploy fix
- Day 61+: Public disclosure (coordinated)

## Updates and Patches

Stay secure:
- Watch repository for security updates
- Update regularly: `pip install --upgrade anonsms-cli`
- Monitor PyTextNow for updates
- Check announcements for security advisories

## Additional Resources

- [OWASP Mobile Security](https://owasp.org/www-project-mobile-security/)
- [EFF Surveillance Self-Defense](https://ssd.eff.org/)
- [TextNow Terms of Service](https://www.textnow.com/terms)
- [FCC Telecommunications Regulations](https://www.fcc.gov/)

---

**Remember:** Perfect anonymity is nearly impossible. Use defense in depth, understand your threat model, and use appropriate tools for your security requirements. For truly sensitive communications, use end-to-end encrypted messaging platforms designed for security (Signal, Wire, etc.).
