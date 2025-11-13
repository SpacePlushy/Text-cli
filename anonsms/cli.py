"""
Command-line interface for Anonymous SMS CLI.
"""

import sys
import click
from pathlib import Path
from typing import Optional

from . import __version__
from .config import Config
from .client import TextNowClient, TextNowAuthHelper
from .numbers import NumberManager
from .utils import (
    print_success,
    print_error,
    print_warning,
    print_info,
    validate_phone_number,
    format_phone_number,
    read_stdin,
    confirm_action,
    handle_error,
    ExitCodes
)


# Global context for passing config between commands
class Context:
    def __init__(self):
        self.config = None
        self.client = None
        self.quiet = False


pass_context = click.make_pass_decorator(Context, ensure=True)


@click.group()
@click.option('--config', 'config_path', type=click.Path(),
              help='Custom config file location')
@click.option('--quiet', is_flag=True, help='Suppress output')
@click.version_option(version=__version__)
@pass_context
def cli(ctx: Context, config_path: Optional[str], quiet: bool):
    """Anonymous SMS CLI - Send SMS messages via TextNow with multi-number support."""
    ctx.quiet = quiet

    # Initialize config
    if config_path:
        ctx.config = Config(Path(config_path))
    else:
        ctx.config = Config()

    # Initialize client if credentials are configured
    if ctx.config.has_credentials():
        try:
            username, password = ctx.config.get_credentials()
            # Note: password here is actually the SID cookie
            ctx.client = TextNowClient(username, password)
        except Exception as e:
            if not quiet:
                print_warning(f"Could not initialize TextNow client: {str(e)}")


@cli.command()
@click.argument('to_number')
@click.argument('message', required=False)
@click.option('--from', 'from_number', help='Send from specific number or alias')
@pass_context
def send(ctx: Context, to_number: str, message: Optional[str], from_number: Optional[str]):
    """Send an SMS message to a phone number.

    TO_NUMBER: Recipient phone number (e.g., +14805551234 or 4805551234)
    MESSAGE: Message content (optional, can be provided via stdin)

    Examples:
        anonsms send +14805551234 "Hello from CLI"
        anonsms send --from work +14805551234 "Using work number"
        echo "Message text" | anonsms send +14805551234
    """
    try:
        # Check authentication
        if not ctx.client:
            print_error(
                "Not authenticated. Please run 'anonsms configure' first.",
                ctx.quiet
            )
            sys.exit(ExitCodes.AUTH_ERROR)

        # Get message from argument or stdin
        if not message:
            message = read_stdin()

        if not message:
            print_error("No message provided. Provide message as argument or via stdin.", ctx.quiet)
            sys.exit(ExitCodes.INVALID_INPUT)

        # Validate recipient number
        if not validate_phone_number(to_number):
            print_error(f"Invalid phone number: {to_number}", ctx.quiet)
            sys.exit(ExitCodes.INVALID_INPUT)

        to_number = format_phone_number(to_number)

        # Resolve sender number
        sender = None
        if from_number:
            sender = ctx.config.resolve_number(from_number)
            if not sender:
                print_error(f"Sender number not found: {from_number}", ctx.quiet)
                print_info("Use 'anonsms numbers list' to see available numbers.", ctx.quiet)
                sys.exit(ExitCodes.NUMBER_MANAGEMENT_ERROR)
        else:
            sender = ctx.config.get_default_number()
            if not sender:
                print_error("No default number configured.", ctx.quiet)
                print_info("Use 'anonsms numbers add' to add a number.", ctx.quiet)
                sys.exit(ExitCodes.NUMBER_MANAGEMENT_ERROR)

        # Confirm send if configured
        if ctx.config.get_setting("confirm_send", False) and not ctx.quiet:
            if not confirm_action(f"Send message to {to_number} from {sender}?"):
                print_info("Send cancelled.", ctx.quiet)
                sys.exit(ExitCodes.SUCCESS)

        # Send message
        print_info(f"Sending message to {to_number}...", ctx.quiet)
        retry_attempts = ctx.config.get_setting("retry_attempts", 3)

        success = ctx.client.send_sms(
            to_number=to_number,
            message=message,
            from_number=sender,
            retry_attempts=retry_attempts
        )

        if success:
            print_success(f"Message sent successfully to {to_number}", ctx.quiet)
            ctx.config.update_last_used(sender)
            sys.exit(ExitCodes.SUCCESS)
        else:
            print_error("Failed to send message", ctx.quiet)
            sys.exit(ExitCodes.GENERAL_ERROR)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


@cli.command()
@click.option('--from', 'from_number', help='Filter messages from specific number')
@click.option('--limit', default=10, help='Maximum number of messages to retrieve')
@pass_context
def inbox(ctx: Context, from_number: Optional[str], limit: int):
    """Check received messages.

    Examples:
        anonsms inbox
        anonsms inbox --from +14805551234
        anonsms inbox --limit 20
    """
    try:
        # Check authentication
        if not ctx.client:
            print_error(
                "Not authenticated. Please run 'anonsms configure' first.",
                ctx.quiet
            )
            sys.exit(ExitCodes.AUTH_ERROR)

        print_info(f"Retrieving last {limit} messages...", ctx.quiet)

        messages = ctx.client.get_messages(from_number=from_number, limit=limit)

        if not messages:
            print_info("No messages found.", ctx.quiet)
            sys.exit(ExitCodes.SUCCESS)

        if not ctx.quiet:
            print(f"\n{'='*80}")
            print(f"{'INBOX':<30} ({len(messages)} message(s))")
            print(f"{'='*80}\n")

            for i, msg in enumerate(messages, 1):
                print(f"Message {i}:")
                print(f"  From: {msg.get('from', 'Unknown')}")
                print(f"  To:   {msg.get('to', 'Unknown')}")
                print(f"  Date: {msg.get('date', 'Unknown')}")
                print(f"  Content: {msg.get('content', '')}")
                print(f"{'-'*80}\n")

        sys.exit(ExitCodes.SUCCESS)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


@cli.command()
@pass_context
def configure(ctx: Context):
    """Set up TextNow credentials.

    This command will guide you through extracting your TextNow session cookie
    and configuring the tool for first use.
    """
    try:
        print("\n" + "="*80)
        print("TEXTNOW AUTHENTICATION SETUP")
        print("="*80)

        # Show instructions
        print(TextNowAuthHelper.get_auth_instructions())

        # Get username
        username = click.prompt("Enter your TextNow username/email", type=str)

        # Get SID cookie
        print("\nNow paste your 'connect.sid' cookie value:")
        sid_cookie = click.prompt("Cookie value", type=str, hide_input=True)

        # Validate cookie format
        if not TextNowAuthHelper.validate_sid_cookie(sid_cookie):
            print_warning("The cookie format doesn't look correct. Proceeding anyway...")

        # Save credentials
        ctx.config.set_credentials(username, sid_cookie, encrypt=True)
        print_success("Credentials saved successfully!")

        # Try to connect and sync numbers
        print_info("\nVerifying connection to TextNow...")

        try:
            client = TextNowClient(username, sid_cookie)

            if client.verify_connection():
                print_success("Successfully connected to TextNow!")

                # Sync numbers
                print_info("\nSyncing phone numbers from your account...")
                number_manager = NumberManager(ctx.config, client)
                number_manager.sync_with_textnow(quiet=False)

                print_success("\nConfiguration complete!")
                print_info("Use 'anonsms numbers list' to see your numbers.")
            else:
                print_error("Failed to verify connection. Please check your credentials.")
                sys.exit(ExitCodes.AUTH_ERROR)

        except Exception as e:
            print_error(f"Connection error: {str(e)}")
            print_warning("Credentials saved, but couldn't verify connection.")
            print_info("Try running 'anonsms numbers list' to verify setup.")

        sys.exit(ExitCodes.SUCCESS)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


@cli.command()
@click.argument('to_number')
@click.option('--from', 'from_number', help='Send from specific number or alias')
@pass_context
def interactive(ctx: Context, to_number: str, from_number: Optional[str]):
    """Start an interactive messaging session.

    TO_NUMBER: Phone number to message

    Examples:
        anonsms interactive +14805551234
        anonsms interactive --from work +14805551234
    """
    try:
        # Check authentication
        if not ctx.client:
            print_error(
                "Not authenticated. Please run 'anonsms configure' first.",
                ctx.quiet
            )
            sys.exit(ExitCodes.AUTH_ERROR)

        # Validate recipient number
        if not validate_phone_number(to_number):
            print_error(f"Invalid phone number: {to_number}", ctx.quiet)
            sys.exit(ExitCodes.INVALID_INPUT)

        to_number = format_phone_number(to_number)

        # Resolve sender number
        sender = None
        if from_number:
            sender = ctx.config.resolve_number(from_number)
        else:
            sender = ctx.config.get_default_number()

        if not sender:
            print_error("No sender number available.", ctx.quiet)
            sys.exit(ExitCodes.NUMBER_MANAGEMENT_ERROR)

        print(f"\n{'='*80}")
        print(f"Interactive Session: {sender} → {to_number}")
        print(f"{'='*80}")
        print("Type your messages below. Press Ctrl+C or type 'exit' to quit.\n")

        retry_attempts = ctx.config.get_setting("retry_attempts", 3)

        while True:
            try:
                message = input(f"{sender} > ").strip()

                if not message:
                    continue

                if message.lower() in ['exit', 'quit', 'q']:
                    print_info("Exiting interactive session.")
                    break

                # Send message
                ctx.client.send_sms(
                    to_number=to_number,
                    message=message,
                    from_number=sender,
                    retry_attempts=retry_attempts
                )

                print_success("Sent ✓")
                ctx.config.update_last_used(sender)

            except KeyboardInterrupt:
                print_info("\nExiting interactive session.")
                break
            except Exception as e:
                print_error(f"Failed to send: {str(e)}")

        sys.exit(ExitCodes.SUCCESS)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


# Numbers management command group
@cli.group()
def numbers():
    """Manage phone numbers."""
    pass


@numbers.command('list')
@pass_context
def numbers_list(ctx: Context):
    """List all configured phone numbers.

    Example:
        anonsms numbers list
    """
    try:
        manager = NumberManager(ctx.config, ctx.client)
        manager.list_numbers(quiet=ctx.quiet)
        sys.exit(ExitCodes.SUCCESS)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


@numbers.command('add')
@click.argument('number', required=False)
@click.option('--alias', help='Set an alias for this number')
@click.option('--default', 'set_default', is_flag=True, help='Set as default number')
@pass_context
def numbers_add(ctx: Context, number: Optional[str], alias: str, set_default: bool):
    """Add a phone number to your configuration.

    NUMBER: Phone number to add (optional - will request new from TextNow if omitted)

    Examples:
        anonsms numbers add +14805551234
        anonsms numbers add +14805551234 --alias work
        anonsms numbers add --default
    """
    try:
        manager = NumberManager(ctx.config, ctx.client)

        if manager.add_number(number, alias, set_default, ctx.quiet):
            sys.exit(ExitCodes.SUCCESS)
        else:
            sys.exit(ExitCodes.NUMBER_MANAGEMENT_ERROR)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


@numbers.command('remove')
@click.argument('number_or_alias')
@click.option('--force', is_flag=True, help='Skip confirmation prompt')
@pass_context
def numbers_remove(ctx: Context, number_or_alias: str, force: bool):
    """Remove a phone number from your configuration.

    NUMBER_OR_ALIAS: Phone number or alias to remove

    Examples:
        anonsms numbers remove +14805551234
        anonsms numbers remove work
        anonsms numbers remove work --force
    """
    try:
        manager = NumberManager(ctx.config, ctx.client)

        if manager.remove_number(number_or_alias, force, ctx.quiet):
            sys.exit(ExitCodes.SUCCESS)
        else:
            sys.exit(ExitCodes.NUMBER_MANAGEMENT_ERROR)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


@numbers.command('set-default')
@click.argument('number_or_alias')
@pass_context
def numbers_set_default(ctx: Context, number_or_alias: str):
    """Set the default phone number.

    NUMBER_OR_ALIAS: Phone number or alias to set as default

    Examples:
        anonsms numbers set-default +14805551234
        anonsms numbers set-default work
    """
    try:
        manager = NumberManager(ctx.config, ctx.client)

        if manager.set_default(number_or_alias, ctx.quiet):
            sys.exit(ExitCodes.SUCCESS)
        else:
            sys.exit(ExitCodes.NUMBER_MANAGEMENT_ERROR)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


@numbers.command('alias')
@click.argument('number_or_alias')
@click.argument('new_alias')
@pass_context
def numbers_alias(ctx: Context, number_or_alias: str, new_alias: str):
    """Set an alias for a phone number.

    NUMBER_OR_ALIAS: Phone number or current alias
    NEW_ALIAS: New alias to set

    Examples:
        anonsms numbers alias +14805551234 work
        anonsms numbers alias work personal
    """
    try:
        manager = NumberManager(ctx.config, ctx.client)

        if manager.set_alias(number_or_alias, new_alias, ctx.quiet):
            sys.exit(ExitCodes.SUCCESS)
        else:
            sys.exit(ExitCodes.NUMBER_MANAGEMENT_ERROR)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


@numbers.command('sync')
@pass_context
def numbers_sync(ctx: Context):
    """Sync configured numbers with TextNow account.

    Fetches all numbers from your TextNow account and adds any missing ones
    to your local configuration.

    Example:
        anonsms numbers sync
    """
    try:
        if not ctx.client:
            print_error(
                "Not authenticated. Please run 'anonsms configure' first.",
                ctx.quiet
            )
            sys.exit(ExitCodes.AUTH_ERROR)

        manager = NumberManager(ctx.config, ctx.client)

        if manager.sync_with_textnow(ctx.quiet):
            sys.exit(ExitCodes.SUCCESS)
        else:
            sys.exit(ExitCodes.GENERAL_ERROR)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


@numbers.command('info')
@click.argument('number_or_alias')
@pass_context
def numbers_info(ctx: Context, number_or_alias: str):
    """Show detailed information about a number.

    NUMBER_OR_ALIAS: Phone number or alias

    Examples:
        anonsms numbers info +14805551234
        anonsms numbers info work
    """
    try:
        manager = NumberManager(ctx.config, ctx.client)

        if manager.get_number_info(number_or_alias, ctx.quiet):
            sys.exit(ExitCodes.SUCCESS)
        else:
            sys.exit(ExitCodes.NUMBER_MANAGEMENT_ERROR)

    except Exception as e:
        sys.exit(handle_error(e, ctx.quiet))


def main():
    """Main entry point for the CLI."""
    try:
        cli()
    except KeyboardInterrupt:
        print_info("\nOperation cancelled by user.")
        sys.exit(ExitCodes.SUCCESS)
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        sys.exit(ExitCodes.GENERAL_ERROR)


if __name__ == '__main__':
    main()
