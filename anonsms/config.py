"""
Configuration management for Anonymous SMS CLI.
Handles credential storage, number management, and settings.
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from cryptography.fernet import Fernet
import base64
import hashlib


class Config:
    """Manages configuration for the Anonymous SMS CLI tool."""

    DEFAULT_CONFIG_DIR = Path.home() / ".anonsms"
    DEFAULT_CONFIG_FILE = DEFAULT_CONFIG_DIR / "config.json"
    KEY_FILE = DEFAULT_CONFIG_DIR / ".key"

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration manager.

        Args:
            config_path: Optional custom path to config file
        """
        self.config_path = config_path or self.DEFAULT_CONFIG_FILE
        self.config_dir = self.config_path.parent
        self.config_data = {}
        self._ensure_config_dir()
        self._init_encryption()
        self.load()

    def _ensure_config_dir(self):
        """Ensure the configuration directory exists."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        # Set restrictive permissions on config directory
        try:
            os.chmod(self.config_dir, 0o700)
        except Exception:
            pass  # May fail on Windows

    def _init_encryption(self):
        """Initialize encryption key for sensitive data."""
        if not self.KEY_FILE.exists():
            # Generate a new key
            key = Fernet.generate_key()
            self.KEY_FILE.write_bytes(key)
            try:
                os.chmod(self.KEY_FILE, 0o600)
            except Exception:
                pass

        key = self.KEY_FILE.read_bytes()
        self.cipher = Fernet(key)

    def _encrypt(self, data: str) -> str:
        """Encrypt sensitive data.

        Args:
            data: String to encrypt

        Returns:
            Encrypted string (base64 encoded)
        """
        encrypted = self.cipher.encrypt(data.encode())
        return base64.b64encode(encrypted).decode()

    def _decrypt(self, data: str) -> str:
        """Decrypt sensitive data.

        Args:
            data: Encrypted string (base64 encoded)

        Returns:
            Decrypted string
        """
        try:
            encrypted = base64.b64decode(data.encode())
            return self.cipher.decrypt(encrypted).decode()
        except Exception:
            return ""

    def load(self):
        """Load configuration from file."""
        if not self.config_path.exists():
            self.config_data = self._get_default_config()
            return

        try:
            with open(self.config_path, 'r') as f:
                self.config_data = json.load(f)
        except (json.JSONDecodeError, IOError):
            self.config_data = self._get_default_config()

    def save(self):
        """Save configuration to file."""
        with open(self.config_path, 'w') as f:
            json.dump(self.config_data, f, indent=2)

        # Set restrictive permissions
        try:
            os.chmod(self.config_path, 0o600)
        except Exception:
            pass

    def _get_default_config(self) -> dict:
        """Get default configuration structure.

        Returns:
            Default configuration dictionary
        """
        return {
            "credentials": {
                "username": "",
                "password": "",
                "encrypted": False
            },
            "numbers": {
                "default": "",
                "list": []
            },
            "settings": {
                "retry_attempts": 3,
                "timeout": 30,
                "confirm_number_removal": True,
                "confirm_send": False,
                "show_timestamps": True
            }
        }

    # Credential Management

    def set_credentials(self, username: str, password: str, encrypt: bool = True):
        """Set TextNow credentials.

        Args:
            username: TextNow username/email
            password: TextNow password
            encrypt: Whether to encrypt the password (default: True)
        """
        self.config_data["credentials"]["username"] = username

        if encrypt:
            self.config_data["credentials"]["password"] = self._encrypt(password)
            self.config_data["credentials"]["encrypted"] = True
        else:
            self.config_data["credentials"]["password"] = password
            self.config_data["credentials"]["encrypted"] = False

        self.save()

    def get_credentials(self) -> tuple[str, str]:
        """Get TextNow credentials.

        Returns:
            Tuple of (username, password)
        """
        username = self.config_data.get("credentials", {}).get("username", "")
        password = self.config_data.get("credentials", {}).get("password", "")
        encrypted = self.config_data.get("credentials", {}).get("encrypted", False)

        # Try environment variables first
        env_user = os.getenv("TEXTNOW_USER")
        env_pass = os.getenv("TEXTNOW_PASS")

        if env_user and env_pass:
            return env_user, env_pass

        if encrypted and password:
            password = self._decrypt(password)

        return username, password

    def has_credentials(self) -> bool:
        """Check if credentials are configured.

        Returns:
            True if credentials are set, False otherwise
        """
        username, password = self.get_credentials()
        return bool(username and password)

    # Number Management

    def add_number(self, number: str, alias: str = "", set_default: bool = False):
        """Add a number to the configuration.

        Args:
            number: Phone number to add
            alias: Optional alias for the number
            set_default: Whether to set as default number
        """
        numbers_list = self.config_data["numbers"]["list"]

        # Check if number already exists
        for num_data in numbers_list:
            if num_data["number"] == number:
                # Update existing entry
                if alias:
                    num_data["alias"] = alias
                num_data["last_used"] = datetime.now().isoformat()
                if set_default:
                    self.config_data["numbers"]["default"] = number
                self.save()
                return

        # Add new number
        number_data = {
            "number": number,
            "alias": alias,
            "created": datetime.now().isoformat(),
            "last_used": datetime.now().isoformat()
        }
        numbers_list.append(number_data)

        # Set as default if it's the first number or requested
        if not self.config_data["numbers"]["default"] or set_default:
            self.config_data["numbers"]["default"] = number

        self.save()

    def remove_number(self, number_or_alias: str) -> bool:
        """Remove a number from the configuration.

        Args:
            number_or_alias: Phone number or alias to remove

        Returns:
            True if removed, False if not found
        """
        number = self.resolve_number(number_or_alias)
        if not number:
            return False

        numbers_list = self.config_data["numbers"]["list"]
        self.config_data["numbers"]["list"] = [
            n for n in numbers_list if n["number"] != number
        ]

        # If removing default number, set new default
        if self.config_data["numbers"]["default"] == number:
            if self.config_data["numbers"]["list"]:
                self.config_data["numbers"]["default"] = \
                    self.config_data["numbers"]["list"][0]["number"]
            else:
                self.config_data["numbers"]["default"] = ""

        self.save()
        return True

    def get_numbers(self) -> List[Dict]:
        """Get list of all numbers.

        Returns:
            List of number dictionaries
        """
        return self.config_data["numbers"]["list"]

    def set_default_number(self, number_or_alias: str) -> bool:
        """Set the default number.

        Args:
            number_or_alias: Phone number or alias to set as default

        Returns:
            True if set, False if number not found
        """
        number = self.resolve_number(number_or_alias)
        if not number:
            return False

        self.config_data["numbers"]["default"] = number
        self.save()
        return True

    def get_default_number(self) -> str:
        """Get the default number.

        Returns:
            Default phone number or empty string
        """
        return self.config_data["numbers"]["default"]

    def set_alias(self, number_or_alias: str, new_alias: str) -> bool:
        """Set an alias for a number.

        Args:
            number_or_alias: Phone number or current alias
            new_alias: New alias to set

        Returns:
            True if set, False if number not found
        """
        number = self.resolve_number(number_or_alias)
        if not number:
            return False

        for num_data in self.config_data["numbers"]["list"]:
            if num_data["number"] == number:
                num_data["alias"] = new_alias
                self.save()
                return True

        return False

    def resolve_number(self, number_or_alias: str) -> Optional[str]:
        """Resolve a number or alias to a phone number.

        Args:
            number_or_alias: Phone number or alias

        Returns:
            Phone number or None if not found
        """
        # First, check if it's already a number in our list
        for num_data in self.config_data["numbers"]["list"]:
            if num_data["number"] == number_or_alias:
                return number_or_alias

        # Check if it's an alias
        for num_data in self.config_data["numbers"]["list"]:
            if num_data.get("alias") == number_or_alias:
                return num_data["number"]

        # If not found in config, assume it's a raw number
        # (for sending to external numbers)
        return number_or_alias

    def update_last_used(self, number: str):
        """Update the last used timestamp for a number.

        Args:
            number: Phone number to update
        """
        for num_data in self.config_data["numbers"]["list"]:
            if num_data["number"] == number:
                num_data["last_used"] = datetime.now().isoformat()
                self.save()
                break

    # Settings Management

    def get_setting(self, key: str, default=None):
        """Get a setting value.

        Args:
            key: Setting key
            default: Default value if not found

        Returns:
            Setting value
        """
        return self.config_data.get("settings", {}).get(key, default)

    def set_setting(self, key: str, value):
        """Set a setting value.

        Args:
            key: Setting key
            value: Setting value
        """
        if "settings" not in self.config_data:
            self.config_data["settings"] = {}

        self.config_data["settings"][key] = value
        self.save()
