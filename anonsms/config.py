"""
Configuration management for the Anonymous SMS CLI tool
"""

import os
import json
import base64
from pathlib import Path
from typing import Optional, Dict, List
from datetime import datetime


class Config:
    """Manages configuration for the Anonymous SMS CLI tool"""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration manager

        Args:
            config_path: Optional custom path to config file
        """
        if config_path:
            self.config_dir = Path(config_path).parent
            self.config_file = Path(config_path)
        else:
            self.config_dir = Path.home() / '.anonsms'
            self.config_file = self.config_dir / 'config.json'

        self.config_dir.mkdir(parents=True, exist_ok=True)
        self._data = self._load()

    def _load(self) -> dict:
        """Load configuration from file"""
        if not self.config_file.exists():
            return self._get_default_config()

        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load config file: {e}")
            return self._get_default_config()

    def _save(self) -> None:
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self._data, f, indent=2)
            # Secure the config file
            os.chmod(self.config_file, 0o600)
        except IOError as e:
            raise IOError(f"Failed to save config: {e}")

    def _get_default_config(self) -> dict:
        """Get default configuration structure"""
        return {
            "credentials": {
                "username": "",
                "password": ""
            },
            "numbers": {
                "default": "",
                "list": []
            },
            "settings": {
                "retry_attempts": 3,
                "timeout": 30,
                "confirm_number_removal": True
            },
            "behavior": {
                "confirm_send": False,
                "show_timestamps": True
            }
        }

    def _encode_password(self, password: str) -> str:
        """
        Simple encoding for password (NOT encryption, just obfuscation)
        For better security, users should use environment variables

        Args:
            password: Plain text password

        Returns:
            str: Encoded password
        """
        return base64.b64encode(password.encode()).decode()

    def _decode_password(self, encoded: str) -> str:
        """
        Decode password

        Args:
            encoded: Encoded password

        Returns:
            str: Plain text password
        """
        try:
            return base64.b64decode(encoded.encode()).decode()
        except Exception:
            return encoded

    def set_credentials(self, username: str, password: str) -> None:
        """
        Set TextNow credentials

        Args:
            username: TextNow username
            password: TextNow password
        """
        self._data["credentials"]["username"] = username
        self._data["credentials"]["password"] = self._encode_password(password)
        self._save()

    def get_credentials(self) -> Dict[str, str]:
        """
        Get TextNow credentials, checking environment variables first

        Returns:
            dict: Dictionary with 'username' and 'password'
        """
        username = os.getenv('TEXTNOW_USER') or self._data["credentials"]["username"]
        password = os.getenv('TEXTNOW_PASS') or self._decode_password(
            self._data["credentials"]["password"]
        )

        return {
            "username": username,
            "password": password
        }

    def add_number(self, number: str, alias: Optional[str] = None) -> None:
        """
        Add a phone number to the configuration

        Args:
            number: Phone number to add
            alias: Optional alias/nickname for the number
        """
        # Check if number already exists
        for num_data in self._data["numbers"]["list"]:
            if num_data["number"] == number:
                # Update existing
                if alias:
                    num_data["alias"] = alias
                num_data["last_used"] = datetime.now().isoformat()
                self._save()
                return

        # Add new number
        number_data = {
            "number": number,
            "alias": alias or "",
            "created": datetime.now().isoformat(),
            "last_used": datetime.now().isoformat()
        }

        self._data["numbers"]["list"].append(number_data)

        # Set as default if it's the first number
        if not self._data["numbers"]["default"]:
            self._data["numbers"]["default"] = number

        self._save()

    def remove_number(self, number_or_alias: str) -> bool:
        """
        Remove a phone number from configuration

        Args:
            number_or_alias: Phone number or alias to remove

        Returns:
            bool: True if removed, False if not found
        """
        number = self.resolve_number(number_or_alias)
        if not number:
            return False

        self._data["numbers"]["list"] = [
            n for n in self._data["numbers"]["list"]
            if n["number"] != number
        ]

        # If we removed the default number, set a new default
        if self._data["numbers"]["default"] == number:
            if self._data["numbers"]["list"]:
                self._data["numbers"]["default"] = self._data["numbers"]["list"][0]["number"]
            else:
                self._data["numbers"]["default"] = ""

        self._save()
        return True

    def get_numbers(self) -> List[Dict[str, str]]:
        """
        Get list of all phone numbers

        Returns:
            list: List of number dictionaries
        """
        return self._data["numbers"]["list"]

    def get_default_number(self) -> Optional[str]:
        """
        Get the default phone number

        Returns:
            str: Default phone number or None
        """
        return self._data["numbers"]["default"] or None

    def set_default_number(self, number_or_alias: str) -> bool:
        """
        Set the default phone number

        Args:
            number_or_alias: Phone number or alias to set as default

        Returns:
            bool: True if set successfully, False if number not found
        """
        number = self.resolve_number(number_or_alias)
        if not number:
            return False

        self._data["numbers"]["default"] = number
        self._save()
        return True

    def set_alias(self, number: str, alias: str) -> bool:
        """
        Set alias for a phone number

        Args:
            number: Phone number
            alias: Alias to set

        Returns:
            bool: True if set successfully, False if number not found
        """
        for num_data in self._data["numbers"]["list"]:
            if num_data["number"] == number:
                num_data["alias"] = alias
                self._save()
                return True
        return False

    def resolve_number(self, number_or_alias: str) -> Optional[str]:
        """
        Resolve alias to actual phone number

        Args:
            number_or_alias: Phone number or alias

        Returns:
            str: Actual phone number or None if not found
        """
        # First check if it's already a number in our list
        for num_data in self._data["numbers"]["list"]:
            if num_data["number"] == number_or_alias:
                return number_or_alias

        # Then check if it's an alias
        for num_data in self._data["numbers"]["list"]:
            if num_data.get("alias") == number_or_alias:
                return num_data["number"]

        return None

    def update_last_used(self, number: str) -> None:
        """
        Update last used timestamp for a number

        Args:
            number: Phone number
        """
        for num_data in self._data["numbers"]["list"]:
            if num_data["number"] == number:
                num_data["last_used"] = datetime.now().isoformat()
                self._save()
                return

    def get_setting(self, key: str, default=None):
        """
        Get a setting value

        Args:
            key: Setting key
            default: Default value if not found

        Returns:
            Setting value or default
        """
        return self._data.get("settings", {}).get(key, default)

    def get_behavior(self, key: str, default=None):
        """
        Get a behavior setting value

        Args:
            key: Behavior key
            default: Default value if not found

        Returns:
            Behavior value or default
        """
        return self._data.get("behavior", {}).get(key, default)

    def is_configured(self) -> bool:
        """
        Check if the tool is configured with credentials

        Returns:
            bool: True if configured, False otherwise
        """
        creds = self.get_credentials()
        return bool(creds["username"] and creds["password"])
