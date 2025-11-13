"""
Number management module for the Anonymous SMS CLI tool
"""

from typing import Optional, List
from .config import Config
from .client import TextNowClient, NumberManagementError
from .utils import (
    format_phone_display,
    normalize_phone_number,
    print_success,
    print_error,
    print_warning,
    confirm_action
)


class NumberManager:
    """Manages TextNow phone numbers"""

    def __init__(self, config: Config, client: Optional[TextNowClient] = None):
        """
        Initialize number manager

        Args:
            config: Configuration instance
            client: Optional TextNow client instance
        """
        self.config = config
        self.client = client

    def list_numbers(self, verbose: bool = True) -> List[dict]:
        """
        List all available numbers

        Args:
            verbose: If True, print formatted output

        Returns:
            list: List of number dictionaries
        """
        numbers = self.config.get_numbers()
        default_number = self.config.get_default_number()

        if verbose:
            if not numbers:
                print_warning("No numbers configured. Add a number with 'anonsms numbers add'")
                return []

            print("\nAvailable Numbers:")
            print("-" * 60)

            for num_data in numbers:
                number = num_data['number']
                alias = num_data.get('alias', '')
                is_default = number == default_number

                # Format display
                display = format_phone_display(number)

                # Build status line
                status_parts = []
                if is_default:
                    status_parts.append("default")
                if alias:
                    status_parts.append(f"alias: {alias}")

                status = f"[{', '.join(status_parts)}]" if status_parts else ""

                # Print number info
                prefix = "* " if is_default else "  "
                print(f"{prefix}{display} {status}")

                # Show metadata if available
                if num_data.get('created'):
                    created_date = num_data['created'].split('T')[0]
                    print(f"    Created: {created_date}")

                if num_data.get('last_used'):
                    last_used_date = num_data['last_used'].split('T')[0]
                    print(f"    Last used: {last_used_date}")

                print()  # Empty line between numbers

            print("-" * 60)
            print(f"Total: {len(numbers)} number(s)")

        return numbers

    def add_number(self, number: Optional[str] = None, alias: Optional[str] = None) -> bool:
        """
        Add a new number to the configuration

        Args:
            number: Phone number to add (if None, fetch from TextNow)
            alias: Optional alias for the number

        Returns:
            bool: True if successful
        """
        try:
            if number:
                # User provided a number
                normalized = normalize_phone_number(number)
                self.config.add_number(normalized, alias)
                display = format_phone_display(normalized)
                alias_msg = f" with alias '{alias}'" if alias else ""
                print_success(f"Added number {display}{alias_msg}")
                return True
            else:
                # Need to fetch from TextNow account
                if not self.client:
                    print_error("Cannot auto-detect number without TextNow client")
                    print_warning("Please provide the number manually: anonsms numbers add +1XXXXXXXXXX")
                    return False

                my_number = self.client.get_my_number()
                if my_number:
                    normalized = normalize_phone_number(my_number)
                    self.config.add_number(normalized, alias)
                    display = format_phone_display(normalized)
                    alias_msg = f" with alias '{alias}'" if alias else ""
                    print_success(f"Added number {display}{alias_msg}")
                    return True
                else:
                    print_error("Could not retrieve your TextNow number")
                    print_warning("Please provide the number manually: anonsms numbers add +1XXXXXXXXXX")
                    return False

        except ValueError as e:
            print_error(str(e))
            return False
        except Exception as e:
            print_error(f"Failed to add number: {e}")
            return False

    def remove_number(self, number_or_alias: str, force: bool = False) -> bool:
        """
        Remove a number from configuration

        Args:
            number_or_alias: Number or alias to remove
            force: Skip confirmation if True

        Returns:
            bool: True if successful
        """
        # Resolve alias to number
        number = self.config.resolve_number(number_or_alias)
        if not number:
            print_error(f"Number or alias '{number_or_alias}' not found")
            print_warning("Use 'anonsms numbers list' to see available numbers")
            return False

        # Check if this is the last number
        numbers = self.config.get_numbers()
        if len(numbers) <= 1:
            print_error("Cannot remove the last number. At least one number must remain.")
            return False

        # Confirm removal
        if not force and self.config.get_setting('confirm_number_removal', True):
            display = format_phone_display(number)
            if not confirm_action(
                f"Are you sure you want to remove {display}? This cannot be undone.",
                default=False
            ):
                print("Cancelled.")
                return False

        # Remove the number
        if self.config.remove_number(number):
            display = format_phone_display(number)
            print_success(f"Removed number {display}")
            return True
        else:
            print_error("Failed to remove number")
            return False

    def set_default(self, number_or_alias: str) -> bool:
        """
        Set default number

        Args:
            number_or_alias: Number or alias to set as default

        Returns:
            bool: True if successful
        """
        # Resolve alias to number
        number = self.config.resolve_number(number_or_alias)
        if not number:
            print_error(f"Number or alias '{number_or_alias}' not found")
            print_warning("Use 'anonsms numbers list' to see available numbers")
            return False

        if self.config.set_default_number(number):
            display = format_phone_display(number)
            print_success(f"Set default number to {display}")
            return True
        else:
            print_error("Failed to set default number")
            return False

    def set_alias(self, number_or_alias: str, new_alias: str) -> bool:
        """
        Set alias for a number

        Args:
            number_or_alias: Number or current alias
            new_alias: New alias to set

        Returns:
            bool: True if successful
        """
        # Resolve to actual number
        number = self.config.resolve_number(number_or_alias)
        if not number:
            print_error(f"Number or alias '{number_or_alias}' not found")
            return False

        if self.config.set_alias(number, new_alias):
            display = format_phone_display(number)
            print_success(f"Set alias '{new_alias}' for {display}")
            return True
        else:
            print_error("Failed to set alias")
            return False

    def get_number_for_send(self, from_number: Optional[str] = None) -> Optional[str]:
        """
        Get the number to use for sending (resolve alias or use default)

        Args:
            from_number: Specified number/alias or None for default

        Returns:
            str: Phone number to use or None if not found
        """
        if from_number:
            # Resolve alias to number
            number = self.config.resolve_number(from_number)
            if not number:
                print_error(f"Number or alias '{from_number}' not found")
                print_warning("Use 'anonsms numbers list' to see available numbers")
                return None
            return number
        else:
            # Use default number
            number = self.config.get_default_number()
            if not number:
                print_error("No default number set")
                print_warning("Add a number with 'anonsms numbers add' or specify with --from")
                return None
            return number
