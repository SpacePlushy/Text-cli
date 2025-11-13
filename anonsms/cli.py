"""
CLI interface for the Anonymous SMS CLI tool
"""

import sys
import argparse
import getpass
from typing import Optional
from . import __version__
from .config import Config
from .client import TextNowClient, AuthenticationError, MessageSendError
from .numbers import NumberManager
from .utils import (
    validate_phone_number,
    normalize_phone_number,
    format_phone_display,
    print_error,
    print_success,
    print_warning,
    print_info,
    confirm_action
)


EXIT_SUCCESS = 0
EXIT_GENERAL_ERROR = 1
EXIT_AUTH_ERROR = 2
EXIT_NETWORK_ERROR = 3
EXIT_INVALID_INPUT = 4
EXIT_NUMBER_MGMT_ERROR = 5


class CLI:
    """Main CLI application"""

    def __init__(self):
        """Initialize CLI"""
        self.config = None
        self.client = None
        self.number_manager = None
        self.quiet = False

    def run(self, args=None):
        """
        Run the CLI application

        Args:
            args: Command line arguments (None = sys.argv)

        Returns:
            int: Exit code
        """
        parser = self._create_parser()
        parsed_args = parser.parse_args(args)

        # Handle global options
        self.quiet = parsed_args.quiet

        # Load configuration
        config_path = getattr(parsed_args, 'config', None)
        self.config = Config(config_path)

        # Route to appropriate command handler
        if hasattr(parsed_args, 'func'):
            try:
                return parsed_args.func(parsed_args)
            except KeyboardInterrupt:
                if not self.quiet:
                    print("\n\nInterrupted by user")
                return EXIT_GENERAL_ERROR
            except Exception as e:
                print_error(f"Unexpected error: {e}")
                return EXIT_GENERAL_ERROR
        else:
            parser.print_help()
            return EXIT_SUCCESS

    def _create_parser(self):
        """Create argument parser"""
        parser = argparse.ArgumentParser(
            prog='anonsms',
            description='Anonymous SMS CLI tool with multiple number management',
            epilog='Use "anonsms <command> --help" for more information about a command'
        )

        parser.add_argument(
            '--version',
            action='version',
            version=f'%(prog)s {__version__}'
        )

        parser.add_argument(
            '--config',
            metavar='PATH',
            help='Custom config file location'
        )

        parser.add_argument(
            '--quiet',
            action='store_true',
            help='Suppress output (for scripts)'
        )

        subparsers = parser.add_subparsers(dest='command', help='Available commands')

        # Configure command
        configure_parser = subparsers.add_parser(
            'configure',
            help='Set up TextNow credentials'
        )
        configure_parser.set_defaults(func=self.cmd_configure)

        # Send command
        send_parser = subparsers.add_parser(
            'send',
            help='Send SMS to a number'
        )
        send_parser.add_argument(
            'to',
            help='Recipient phone number'
        )
        send_parser.add_argument(
            'message',
            nargs='?',
            help='Message text (or read from stdin if not provided)'
        )
        send_parser.add_argument(
            '--from',
            dest='from_number',
            metavar='NUMBER',
            help='Send from specific number or alias'
        )
        send_parser.set_defaults(func=self.cmd_send)

        # Inbox command
        inbox_parser = subparsers.add_parser(
            'inbox',
            help='Check received messages'
        )
        inbox_parser.add_argument(
            '--from',
            dest='from_number',
            metavar='NUMBER',
            help='Use specific number or alias'
        )
        inbox_parser.add_argument(
            '--limit',
            type=int,
            default=20,
            help='Maximum number of messages to show (default: 20)'
        )
        inbox_parser.set_defaults(func=self.cmd_inbox)

        # Interactive command
        interactive_parser = subparsers.add_parser(
            'interactive',
            help='Start interactive messaging session'
        )
        interactive_parser.add_argument(
            'to',
            help='Recipient phone number'
        )
        interactive_parser.add_argument(
            '--from',
            dest='from_number',
            metavar='NUMBER',
            help='Send from specific number or alias'
        )
        interactive_parser.set_defaults(func=self.cmd_interactive)

        # Numbers command group
        numbers_parser = subparsers.add_parser(
            'numbers',
            help='Manage phone numbers'
        )
        numbers_subparsers = numbers_parser.add_subparsers(
            dest='numbers_command',
            help='Number management commands'
        )

        # numbers list
        list_parser = numbers_subparsers.add_parser(
            'list',
            help='List all your numbers'
        )
        list_parser.set_defaults(func=self.cmd_numbers_list)

        # numbers add
        add_parser = numbers_subparsers.add_parser(
            'add',
            help='Add a new number'
        )
        add_parser.add_argument(
            'number',
            nargs='?',
            help='Phone number to add (auto-detect if not provided)'
        )
        add_parser.add_argument(
            '--alias',
            help='Alias/nickname for the number'
        )
        add_parser.set_defaults(func=self.cmd_numbers_add)

        # numbers remove
        remove_parser = numbers_subparsers.add_parser(
            'remove',
            help='Remove a number'
        )
        remove_parser.add_argument(
            'number',
            help='Phone number or alias to remove'
        )
        remove_parser.add_argument(
            '--force',
            action='store_true',
            help='Skip confirmation'
        )
        remove_parser.set_defaults(func=self.cmd_numbers_remove)

        # numbers set-default
        default_parser = numbers_subparsers.add_parser(
            'set-default',
            help='Set default sending number'
        )
        default_parser.add_argument(
            'number',
            help='Phone number or alias to set as default'
        )
        default_parser.set_defaults(func=self.cmd_numbers_set_default)

        # numbers alias
        alias_parser = numbers_subparsers.add_parser(
            'alias',
            help='Set alias for a number'
        )
        alias_parser.add_argument(
            'number',
            help='Phone number or current alias'
        )
        alias_parser.add_argument(
            'alias',
            help='New alias to set'
        )
        alias_parser.set_defaults(func=self.cmd_numbers_alias)

        return parser

    def _init_client(self) -> bool:
        """
        Initialize TextNow client

        Returns:
            bool: True if successful
        """
        if not self.config.is_configured():
            print_error("Not configured. Run 'anonsms configure' first.")
            return False

        creds = self.config.get_credentials()
        try:
            self.client = TextNowClient(
                creds['username'],
                creds['password'],
                retry_attempts=self.config.get_setting('retry_attempts', 3),
                timeout=self.config.get_setting('timeout', 30)
            )
            self.number_manager = NumberManager(self.config, self.client)
            return True
        except AuthenticationError as e:
            print_error(str(e))
            print_warning("Run 'anonsms configure' to update credentials")
            return False

    def cmd_configure(self, args) -> int:
        """Handle configure command"""
        print("TextNow Configuration")
        print("-" * 40)
        print("Enter your TextNow credentials.")
        print("Note: Password will be stored encoded (not encrypted).")
        print("For better security, use environment variables:")
        print("  TEXTNOW_USER and TEXTNOW_PASS")
        print()

        username = input("TextNow username/email: ").strip()
        if not username:
            print_error("Username cannot be empty")
            return EXIT_INVALID_INPUT

        password = getpass.getpass("TextNow password (SID cookie): ").strip()
        if not password:
            print_error("Password cannot be empty")
            return EXIT_INVALID_INPUT

        # Save credentials
        self.config.set_credentials(username, password)
        print_success("Credentials saved")

        # Try to connect and fetch user's number
        print("\nTesting connection...")
        try:
            client = TextNowClient(username, password)
            if client.test_connection():
                print_success("Connection successful!")

                # Try to get user's number
                my_number = client.get_my_number()
                if my_number:
                    normalized = normalize_phone_number(my_number)
                    self.config.add_number(normalized)
                    display = format_phone_display(normalized)
                    print_success(f"Added your number: {display}")
                else:
                    print_warning("Could not auto-detect your number")
                    print_info("Add your number manually: anonsms numbers add +1XXXXXXXXXX")
            else:
                print_warning("Could not verify connection")

        except Exception as e:
            print_warning(f"Could not test connection: {e}")
            print_info("Your credentials have been saved. You can test later.")

        print("\n" + "=" * 40)
        print_success("Configuration complete!")
        print("Next steps:")
        print("  1. List your numbers: anonsms numbers list")
        print("  2. Send a message: anonsms send +1XXXXXXXXXX 'Hello!'")

        return EXIT_SUCCESS

    def cmd_send(self, args) -> int:
        """Handle send command"""
        if not self._init_client():
            return EXIT_AUTH_ERROR

        # Validate recipient number
        if not validate_phone_number(args.to):
            print_error(f"Invalid phone number: {args.to}")
            return EXIT_INVALID_INPUT

        to_number = normalize_phone_number(args.to)

        # Get message content
        if args.message:
            message = args.message
        else:
            # Read from stdin
            if not self.quiet:
                print_info("Reading message from stdin (Ctrl+D to finish):")
            message = sys.stdin.read().strip()
            if not message:
                print_error("Message cannot be empty")
                return EXIT_INVALID_INPUT

        # Get sending number
        from_number = self.number_manager.get_number_for_send(args.from_number)
        if not from_number:
            return EXIT_NUMBER_MGMT_ERROR

        # Confirm send if configured
        if not self.quiet and self.config.get_behavior('confirm_send', False):
            to_display = format_phone_display(to_number)
            from_display = format_phone_display(from_number)
            print(f"\nFrom: {from_display}")
            print(f"To: {to_display}")
            print(f"Message: {message[:50]}{'...' if len(message) > 50 else ''}")
            if not confirm_action("Send this message?", default=True):
                print("Cancelled.")
                return EXIT_SUCCESS

        # Send message
        try:
            self.client.send_sms(from_number, to_number, message)
            self.config.update_last_used(from_number)

            if not self.quiet:
                to_display = format_phone_display(to_number)
                print_success(f"Message sent to {to_display}")

            return EXIT_SUCCESS

        except MessageSendError as e:
            print_error(str(e))
            return EXIT_NETWORK_ERROR
        except Exception as e:
            print_error(f"Failed to send message: {e}")
            return EXIT_GENERAL_ERROR

    def cmd_inbox(self, args) -> int:
        """Handle inbox command"""
        if not self._init_client():
            return EXIT_AUTH_ERROR

        # Get number to check
        from_number = None
        if args.from_number:
            from_number = self.number_manager.get_number_for_send(args.from_number)
            if not from_number:
                return EXIT_NUMBER_MGMT_ERROR

        # Fetch messages
        try:
            messages = self.client.get_messages(from_number, limit=args.limit)

            if not messages:
                if not self.quiet:
                    print_info("No messages found")
                return EXIT_SUCCESS

            if not self.quiet:
                print(f"\nMessages ({len(messages)}):")
                print("=" * 60)

                for msg in messages:
                    from_display = format_phone_display(msg['from'])
                    direction = "←" if msg['direction'] == 'incoming' else "→"

                    print(f"\n{direction} From: {from_display}")
                    if self.config.get_behavior('show_timestamps', True):
                        print(f"  Time: {msg['timestamp']}")
                    print(f"  Message: {msg['message']}")

                print("\n" + "=" * 60)

            return EXIT_SUCCESS

        except Exception as e:
            print_error(f"Failed to retrieve messages: {e}")
            return EXIT_NETWORK_ERROR

    def cmd_interactive(self, args) -> int:
        """Handle interactive command"""
        if not self._init_client():
            return EXIT_AUTH_ERROR

        # Validate recipient
        if not validate_phone_number(args.to):
            print_error(f"Invalid phone number: {args.to}")
            return EXIT_INVALID_INPUT

        to_number = normalize_phone_number(args.to)
        to_display = format_phone_display(to_number)

        # Get sending number
        from_number = self.number_manager.get_number_for_send(args.from_number)
        if not from_number:
            return EXIT_NUMBER_MGMT_ERROR

        from_display = format_phone_display(from_number)

        print(f"\nInteractive session with {to_display}")
        print(f"Sending from: {from_display}")
        print("Type your message and press Enter to send.")
        print("Type 'quit' or 'exit' to end session, 'inbox' to check messages.\n")

        while True:
            try:
                message = input("> ").strip()

                if not message:
                    continue

                if message.lower() in ['quit', 'exit', 'q']:
                    print("Ending session.")
                    break

                if message.lower() == 'inbox':
                    # Show recent messages
                    messages = self.client.get_messages(to_number, limit=5)
                    if messages:
                        print("\nRecent messages:")
                        for msg in messages:
                            direction = "←" if msg['direction'] == 'incoming' else "→"
                            print(f"{direction} {msg['message']}")
                        print()
                    else:
                        print("No messages.\n")
                    continue

                # Send message
                self.client.send_sms(from_number, to_number, message)
                print_success("Sent")

            except KeyboardInterrupt:
                print("\n\nEnding session.")
                break
            except Exception as e:
                print_error(f"Error: {e}")

        return EXIT_SUCCESS

    def cmd_numbers_list(self, args) -> int:
        """Handle numbers list command"""
        self.number_manager = NumberManager(self.config)
        self.number_manager.list_numbers(verbose=not self.quiet)
        return EXIT_SUCCESS

    def cmd_numbers_add(self, args) -> int:
        """Handle numbers add command"""
        # Initialize client if we need to auto-detect
        if not args.number:
            if not self._init_client():
                return EXIT_AUTH_ERROR
        else:
            self.number_manager = NumberManager(self.config)

        success = self.number_manager.add_number(args.number, args.alias)
        return EXIT_SUCCESS if success else EXIT_NUMBER_MGMT_ERROR

    def cmd_numbers_remove(self, args) -> int:
        """Handle numbers remove command"""
        self.number_manager = NumberManager(self.config)
        success = self.number_manager.remove_number(args.number, args.force)
        return EXIT_SUCCESS if success else EXIT_NUMBER_MGMT_ERROR

    def cmd_numbers_set_default(self, args) -> int:
        """Handle numbers set-default command"""
        self.number_manager = NumberManager(self.config)
        success = self.number_manager.set_default(args.number)
        return EXIT_SUCCESS if success else EXIT_NUMBER_MGMT_ERROR

    def cmd_numbers_alias(self, args) -> int:
        """Handle numbers alias command"""
        self.number_manager = NumberManager(self.config)
        success = self.number_manager.set_alias(args.number, args.alias)
        return EXIT_SUCCESS if success else EXIT_NUMBER_MGMT_ERROR


def main():
    """Main entry point"""
    cli = CLI()
    sys.exit(cli.run())


if __name__ == '__main__':
    main()
