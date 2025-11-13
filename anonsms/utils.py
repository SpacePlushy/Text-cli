"""
Utility functions for the Anonymous SMS CLI tool
"""

import re
import sys
from typing import Optional


def validate_phone_number(phone: str) -> bool:
    """
    Validate if a phone number is in correct format.
    Accepts formats: +1XXXXXXXXXX, 1XXXXXXXXXX, XXXXXXXXXX

    Args:
        phone: Phone number string to validate

    Returns:
        bool: True if valid, False otherwise
    """
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\).]', '', phone)

    # Check if it matches US/Canadian format
    if re.match(r'^\+?1?\d{10}$', cleaned):
        return True
    return False


def normalize_phone_number(phone: str) -> str:
    """
    Normalize phone number to E.164 format (+1XXXXXXXXXX)

    Args:
        phone: Phone number string to normalize

    Returns:
        str: Normalized phone number

    Raises:
        ValueError: If phone number is invalid
    """
    if not validate_phone_number(phone):
        raise ValueError(f"Invalid phone number format: {phone}")

    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)

    # Add country code if missing
    if len(digits) == 10:
        digits = '1' + digits
    elif len(digits) == 11 and digits[0] == '1':
        pass
    else:
        raise ValueError(f"Invalid phone number format: {phone}")

    return f"+{digits}"


def format_phone_display(phone: str) -> str:
    """
    Format phone number for display: +1 (XXX) XXX-XXXX

    Args:
        phone: Normalized phone number

    Returns:
        str: Formatted phone number
    """
    digits = re.sub(r'\D', '', phone)
    if len(digits) == 11 and digits[0] == '1':
        return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
    return phone


def confirm_action(prompt: str, default: bool = False) -> bool:
    """
    Ask user for confirmation

    Args:
        prompt: Confirmation prompt message
        default: Default value if user just presses enter

    Returns:
        bool: True if user confirms, False otherwise
    """
    default_str = "Y/n" if default else "y/N"
    response = input(f"{prompt} ({default_str}): ").strip().lower()

    if not response:
        return default

    return response in ['y', 'yes']


def print_error(message: str) -> None:
    """
    Print error message to stderr

    Args:
        message: Error message to print
    """
    print(f"Error: {message}", file=sys.stderr)


def print_success(message: str) -> None:
    """
    Print success message to stdout

    Args:
        message: Success message to print
    """
    print(f"✓ {message}")


def print_warning(message: str) -> None:
    """
    Print warning message to stdout

    Args:
        message: Warning message to print
    """
    print(f"⚠ {message}")


def print_info(message: str) -> None:
    """
    Print info message to stdout

    Args:
        message: Info message to print
    """
    print(f"ℹ {message}")
