"""
Utility functions for Anonymous SMS CLI.
"""

import re
import sys
from typing import Optional
from datetime import datetime
import colorama
from colorama import Fore, Style

# Initialize colorama for cross-platform colored output
colorama.init(autoreset=True)


def format_phone_number(number: str) -> str:
    """Format a phone number to E.164 format (+1XXXXXXXXXX).

    Args:
        number: Phone number in various formats

    Returns:
        Formatted phone number

    Raises:
        ValueError: If number is invalid
    """
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', number)

    # Handle different formats
    if len(digits) == 10:
        # Assume US/Canada, add +1
        return f"+1{digits}"
    elif len(digits) == 11 and digits.startswith('1'):
        # Already has country code
        return f"+{digits}"
    elif digits.startswith('+'):
        return digits
    else:
        # Try to use as-is if it starts with +
        if number.startswith('+'):
            return number
        raise ValueError(f"Invalid phone number format: {number}")


def validate_phone_number(number: str) -> bool:
    """Validate a phone number format.

    Args:
        number: Phone number to validate

    Returns:
        True if valid, False otherwise
    """
    try:
        formatted = format_phone_number(number)
        # Check if it matches E.164 format for US/Canada
        return bool(re.match(r'^\+1\d{10}$', formatted))
    except ValueError:
        return False


def print_success(message: str, quiet: bool = False):
    """Print a success message in green.

    Args:
        message: Message to print
        quiet: If True, suppress output
    """
    if not quiet:
        print(f"{Fore.GREEN}✓ {message}{Style.RESET_ALL}")


def print_error(message: str, quiet: bool = False):
    """Print an error message in red.

    Args:
        message: Message to print
        quiet: If True, suppress output
    """
    if not quiet:
        print(f"{Fore.RED}✗ {message}{Style.RESET_ALL}", file=sys.stderr)


def print_warning(message: str, quiet: bool = False):
    """Print a warning message in yellow.

    Args:
        message: Message to print
        quiet: If True, suppress output
    """
    if not quiet:
        print(f"{Fore.YELLOW}⚠ {message}{Style.RESET_ALL}")


def print_info(message: str, quiet: bool = False):
    """Print an info message in blue.

    Args:
        message: Message to print
        quiet: If True, suppress output
    """
    if not quiet:
        print(f"{Fore.CYAN}ℹ {message}{Style.RESET_ALL}")


def confirm_action(prompt: str, default: bool = False) -> bool:
    """Ask user for confirmation.

    Args:
        prompt: Confirmation prompt
        default: Default value if user just presses Enter

    Returns:
        True if confirmed, False otherwise
    """
    default_str = "Y/n" if default else "y/N"
    response = input(f"{prompt} ({default_str}): ").strip().lower()

    if not response:
        return default

    return response in ['y', 'yes']


def format_timestamp(iso_timestamp: str) -> str:
    """Format an ISO timestamp to a readable format.

    Args:
        iso_timestamp: ISO format timestamp string

    Returns:
        Formatted timestamp string
    """
    try:
        dt = datetime.fromisoformat(iso_timestamp)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except (ValueError, AttributeError):
        return iso_timestamp


def truncate_message(message: str, max_length: int = 100) -> str:
    """Truncate a message to a maximum length.

    Args:
        message: Message to truncate
        max_length: Maximum length

    Returns:
        Truncated message with ellipsis if needed
    """
    if len(message) <= max_length:
        return message
    return message[:max_length - 3] + "..."


def read_stdin() -> Optional[str]:
    """Read message content from stdin.

    Returns:
        Message content or None if stdin is not available
    """
    if not sys.stdin.isatty():
        content = sys.stdin.read().strip()
        return content if content else None
    return None


def format_number_display(number_data: dict, is_default: bool = False) -> str:
    """Format a number entry for display.

    Args:
        number_data: Number data dictionary
        is_default: Whether this is the default number

    Returns:
        Formatted string for display
    """
    number = number_data.get("number", "")
    alias = number_data.get("alias", "")
    last_used = number_data.get("last_used", "")

    # Format the number with area code highlighted
    display_parts = []

    # Add marker for default
    if is_default:
        display_parts.append(f"{Fore.GREEN}* {Style.RESET_ALL}")
    else:
        display_parts.append("  ")

    # Add the number
    display_parts.append(number)

    # Add default tag
    if is_default:
        display_parts.append(f" {Fore.GREEN}[default]{Style.RESET_ALL}")

    # Add alias if present
    if alias:
        display_parts.append(f" {Fore.CYAN}(alias: {alias}){Style.RESET_ALL}")

    # Add last used date
    if last_used:
        formatted_date = format_timestamp(last_used)
        display_parts.append(f" {Fore.YELLOW}[Last used: {formatted_date}]{Style.RESET_ALL}")

    return "".join(display_parts)


class ExitCodes:
    """Exit codes for the CLI."""
    SUCCESS = 0
    GENERAL_ERROR = 1
    AUTH_ERROR = 2
    NETWORK_ERROR = 3
    INVALID_INPUT = 4
    NUMBER_MANAGEMENT_ERROR = 5


def handle_error(error: Exception, quiet: bool = False) -> int:
    """Handle an error and return appropriate exit code.

    Args:
        error: Exception that occurred
        quiet: If True, suppress error output

    Returns:
        Appropriate exit code
    """
    error_message = str(error)
    error_type = type(error).__name__

    # Determine exit code based on error type
    if "auth" in error_message.lower() or "login" in error_message.lower():
        print_error(f"Authentication error: {error_message}", quiet)
        return ExitCodes.AUTH_ERROR
    elif "network" in error_message.lower() or "connection" in error_message.lower():
        print_error(f"Network error: {error_message}", quiet)
        return ExitCodes.NETWORK_ERROR
    elif "invalid" in error_message.lower() or "format" in error_message.lower():
        print_error(f"Invalid input: {error_message}", quiet)
        return ExitCodes.INVALID_INPUT
    elif "number" in error_message.lower():
        print_error(f"Number management error: {error_message}", quiet)
        return ExitCodes.NUMBER_MANAGEMENT_ERROR
    else:
        print_error(f"Error ({error_type}): {error_message}", quiet)
        return ExitCodes.GENERAL_ERROR
