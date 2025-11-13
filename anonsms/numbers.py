"""
Number management operations for Anonymous SMS CLI.
"""

from typing import List, Optional
from .config import Config
from .client import TextNowClient
from .utils import (
    print_success,
    print_error,
    print_warning,
    print_info,
    format_number_display,
    confirm_action
)


class NumberManager:
    """Manages phone numbers for the Anonymous SMS CLI."""

    def __init__(self, config: Config, client: Optional[TextNowClient] = None):
        """Initialize number manager.

        Args:
            config: Configuration instance
            client: Optional TextNow client instance
        """
        self.config = config
        self.client = client

    def list_numbers(self, quiet: bool = False) -> List[dict]:
        """List all configured numbers.

        Args:
            quiet: If True, suppress output

        Returns:
            List of number dictionaries
        """
        numbers = self.config.get_numbers()
        default_number = self.config.get_default_number()

        if not numbers:
            print_warning("No numbers configured.", quiet)
            print_info("Add a number using: anonsms numbers add", quiet)
            return []

        if not quiet:
            print("\nAvailable Numbers:")
            print("-" * 80)
            for num_data in numbers:
                is_default = (num_data["number"] == default_number)
                display = format_number_display(num_data, is_default)
                print(display)
            print("-" * 80)
            print(f"\nTotal: {len(numbers)} number(s)")

        return numbers

    def add_number(
        self,
        number: Optional[str] = None,
        alias: str = "",
        set_default: bool = False,
        quiet: bool = False
    ) -> bool:
        """Add a number to the configuration.

        Args:
            number: Phone number to add (None to get from TextNow)
            alias: Optional alias for the number
            set_default: Whether to set as default
            quiet: If True, suppress output

        Returns:
            True if successful, False otherwise
        """
        try:
            if number:
                # Add existing number
                self.config.add_number(number, alias, set_default)
                print_success(f"Added number: {number}", quiet)

                if alias:
                    print_info(f"Alias set to: {alias}", quiet)

                if set_default:
                    print_info("Set as default number", quiet)

                return True
            else:
                # Try to get new number from TextNow
                if not self.client:
                    print_error(
                        "Cannot get new number: Not authenticated. "
                        "Please run 'anonsms configure' first.",
                        quiet
                    )
                    return False

                print_info("Requesting new number from TextNow...", quiet)

                try:
                    new_number = self.client.get_new_number()

                    if new_number:
                        self.config.add_number(new_number, alias, set_default)
                        print_success(f"Successfully obtained new number: {new_number}", quiet)

                        if alias:
                            print_info(f"Alias set to: {alias}", quiet)

                        return True
                    else:
                        print_error("Failed to obtain new number from TextNow.", quiet)
                        return False

                except NotImplementedError as e:
                    print_error(str(e), quiet)
                    print_info(
                        "To add a number manually, use: anonsms numbers add <phone_number>",
                        quiet
                    )
                    return False

        except Exception as e:
            print_error(f"Failed to add number: {str(e)}", quiet)
            return False

    def remove_number(
        self,
        number_or_alias: str,
        force: bool = False,
        quiet: bool = False
    ) -> bool:
        """Remove a number from configuration.

        Args:
            number_or_alias: Phone number or alias to remove
            force: If True, skip confirmation
            quiet: If True, suppress output

        Returns:
            True if successful, False otherwise
        """
        # Resolve to actual number
        number = self.config.resolve_number(number_or_alias)

        if not number:
            print_error(f"Number not found: {number_or_alias}", quiet)
            print_info("Use 'anonsms numbers list' to see available numbers.", quiet)
            return False

        # Check if this is the last number
        numbers = self.config.get_numbers()
        if len(numbers) <= 1:
            print_error(
                "Cannot remove the last number. You must have at least one number configured.",
                quiet
            )
            return False

        # Confirm removal
        if not force and self.config.get_setting("confirm_number_removal", True):
            if not confirm_action(
                f"Are you sure you want to remove {number}? This cannot be undone."
            ):
                print_info("Removal cancelled.", quiet)
                return False

        # Try to release from TextNow if client is available
        if self.client and not quiet:
            try:
                print_info("Attempting to release number from TextNow...", quiet)
                self.client.release_number(number)
                print_success(f"Released number from TextNow: {number}", quiet)
            except NotImplementedError:
                print_warning(
                    "Cannot release number via API. "
                    "Please remove it manually from TextNow website.",
                    quiet
                )
            except Exception as e:
                print_warning(
                    f"Could not release number from TextNow: {str(e)}",
                    quiet
                )

        # Remove from config
        if self.config.remove_number(number):
            print_success(f"Removed number from configuration: {number}", quiet)
            return True
        else:
            print_error(f"Failed to remove number: {number}", quiet)
            return False

    def set_default(
        self,
        number_or_alias: str,
        quiet: bool = False
    ) -> bool:
        """Set the default number.

        Args:
            number_or_alias: Phone number or alias to set as default
            quiet: If True, suppress output

        Returns:
            True if successful, False otherwise
        """
        number = self.config.resolve_number(number_or_alias)

        if not number:
            print_error(f"Number not found: {number_or_alias}", quiet)
            print_info("Use 'anonsms numbers list' to see available numbers.", quiet)
            return False

        # Check if number exists in config
        numbers = self.config.get_numbers()
        number_exists = any(n["number"] == number for n in numbers)

        if not number_exists:
            print_error(f"Number not in your configuration: {number}", quiet)
            return False

        if self.config.set_default_number(number):
            print_success(f"Set default number to: {number}", quiet)

            # Show alias if it has one
            for num_data in numbers:
                if num_data["number"] == number and num_data.get("alias"):
                    print_info(f"Alias: {num_data['alias']}", quiet)

            return True
        else:
            print_error(f"Failed to set default number: {number}", quiet)
            return False

    def set_alias(
        self,
        number_or_alias: str,
        new_alias: str,
        quiet: bool = False
    ) -> bool:
        """Set an alias for a number.

        Args:
            number_or_alias: Phone number or current alias
            new_alias: New alias to set
            quiet: If True, suppress output

        Returns:
            True if successful, False otherwise
        """
        number = self.config.resolve_number(number_or_alias)

        if not number:
            print_error(f"Number not found: {number_or_alias}", quiet)
            print_info("Use 'anonsms numbers list' to see available numbers.", quiet)
            return False

        if self.config.set_alias(number, new_alias):
            print_success(f"Set alias '{new_alias}' for number: {number}", quiet)
            return True
        else:
            print_error(f"Failed to set alias for number: {number}", quiet)
            return False

    def sync_with_textnow(self, quiet: bool = False) -> bool:
        """Sync configured numbers with TextNow account.

        Fetches all numbers from TextNow and adds any missing ones to config.

        Args:
            quiet: If True, suppress output

        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            print_error(
                "Cannot sync: Not authenticated. Please run 'anonsms configure' first.",
                quiet
            )
            return False

        try:
            print_info("Fetching numbers from TextNow account...", quiet)
            textnow_numbers = self.client.get_my_numbers()

            if not textnow_numbers:
                print_warning("No numbers found in your TextNow account.", quiet)
                return False

            print_info(f"Found {len(textnow_numbers)} number(s) in TextNow account.", quiet)

            # Get currently configured numbers
            configured_numbers = [n["number"] for n in self.config.get_numbers()]

            # Add any missing numbers
            added_count = 0
            for number in textnow_numbers:
                if number not in configured_numbers:
                    self.config.add_number(number, "", set_default=(added_count == 0))
                    print_success(f"Added number from TextNow: {number}", quiet)
                    added_count += 1

            if added_count > 0:
                print_success(f"Synced {added_count} new number(s) from TextNow.", quiet)
            else:
                print_info("All TextNow numbers are already configured.", quiet)

            return True

        except Exception as e:
            print_error(f"Failed to sync with TextNow: {str(e)}", quiet)
            return False

    def get_number_info(
        self,
        number_or_alias: str,
        quiet: bool = False
    ) -> Optional[dict]:
        """Get information about a specific number.

        Args:
            number_or_alias: Phone number or alias
            quiet: If True, suppress output

        Returns:
            Number information dictionary or None if not found
        """
        number = self.config.resolve_number(number_or_alias)

        if not number:
            print_error(f"Number not found: {number_or_alias}", quiet)
            return None

        # Find the number data
        for num_data in self.config.get_numbers():
            if num_data["number"] == number:
                if not quiet:
                    is_default = (number == self.config.get_default_number())
                    print("\nNumber Information:")
                    print("-" * 80)
                    print(format_number_display(num_data, is_default))
                    print("-" * 80)

                return num_data

        return None
