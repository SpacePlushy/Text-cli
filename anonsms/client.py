"""
TextNow client wrapper for Anonymous SMS CLI.
Provides a simplified interface to PyTextNow library.
"""

import time
from typing import List, Dict, Optional
from pytextnow import Client as PyTextNowClient
from .utils import format_phone_number, validate_phone_number


class TextNowClient:
    """Wrapper around PyTextNow client with retry logic and error handling."""

    def __init__(self, username: str, sid_cookie: str, csrf_token: str = None):
        """Initialize TextNow client.

        Args:
            username: TextNow username/email
            sid_cookie: TextNow SID cookie value
            csrf_token: Optional CSRF token
        """
        self.username = username
        self.sid_cookie = sid_cookie
        self.csrf_token = csrf_token
        self.client = None
        self._connect()

    def _connect(self):
        """Connect to TextNow service."""
        try:
            # PyTextNow uses cookies for authentication
            self.client = PyTextNowClient(
                username=self.username,
                sid_cookie=self.sid_cookie,
                csrf_token=self.csrf_token
            )
        except Exception as e:
            raise ConnectionError(f"Failed to connect to TextNow: {str(e)}")

    def send_sms(
        self,
        to_number: str,
        message: str,
        from_number: Optional[str] = None,
        retry_attempts: int = 3
    ) -> bool:
        """Send an SMS message.

        Args:
            to_number: Recipient phone number
            message: Message content
            from_number: Optional sender number (must be owned by account)
            retry_attempts: Number of retry attempts on failure

        Returns:
            True if sent successfully, False otherwise

        Raises:
            ValueError: If phone number is invalid
            ConnectionError: If network error occurs after retries
        """
        # Validate and format recipient number
        if not validate_phone_number(to_number):
            raise ValueError(f"Invalid recipient phone number: {to_number}")

        to_number = format_phone_number(to_number)

        # Retry logic with exponential backoff
        last_error = None
        for attempt in range(retry_attempts):
            try:
                if from_number:
                    # Send from specific number
                    self.client.send_sms(to_number, message, from_number=from_number)
                else:
                    # Send from default number
                    self.client.send_sms(to_number, message)

                return True

            except Exception as e:
                last_error = e
                if attempt < retry_attempts - 1:
                    # Wait before retrying (exponential backoff)
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                continue

        # All retries failed
        raise ConnectionError(
            f"Failed to send SMS after {retry_attempts} attempts: {str(last_error)}"
        )

    def get_messages(
        self,
        from_number: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """Get received messages.

        Args:
            from_number: Optional filter by sender number
            limit: Maximum number of messages to retrieve

        Returns:
            List of message dictionaries with keys: 'from', 'to', 'content', 'date'
        """
        try:
            messages = self.client.get_messages()

            # Convert to our format
            formatted_messages = []
            for msg in messages[:limit]:
                msg_dict = {
                    'from': getattr(msg, 'number', 'Unknown'),
                    'to': getattr(msg, 'my_number', ''),
                    'content': getattr(msg, 'content', ''),
                    'date': getattr(msg, 'date', '')
                }

                # Filter by sender if specified
                if from_number:
                    if msg_dict['from'] == format_phone_number(from_number):
                        formatted_messages.append(msg_dict)
                else:
                    formatted_messages.append(msg_dict)

            return formatted_messages

        except Exception as e:
            raise ConnectionError(f"Failed to retrieve messages: {str(e)}")

    def get_my_numbers(self) -> List[str]:
        """Get list of phone numbers associated with account.

        Returns:
            List of phone numbers owned by this account
        """
        try:
            # PyTextNow typically exposes available numbers
            numbers = []

            # Try to get the primary number
            if hasattr(self.client, 'get_phone_number'):
                primary = self.client.get_phone_number()
                if primary:
                    numbers.append(format_phone_number(primary))

            # Try to get additional numbers if API supports it
            if hasattr(self.client, 'get_phone_numbers'):
                all_numbers = self.client.get_phone_numbers()
                for num in all_numbers:
                    formatted = format_phone_number(num)
                    if formatted not in numbers:
                        numbers.append(formatted)

            return numbers

        except Exception as e:
            raise ConnectionError(f"Failed to retrieve phone numbers: {str(e)}")

    def get_new_number(self, area_code: Optional[str] = None) -> Optional[str]:
        """Request a new phone number from TextNow.

        Args:
            area_code: Optional preferred area code (e.g., "480")

        Returns:
            New phone number if successful, None otherwise

        Raises:
            ConnectionError: If unable to get new number
        """
        try:
            # Note: PyTextNow may not support getting new numbers via API
            # This would typically require web interface interaction
            # This is a placeholder for the functionality

            if hasattr(self.client, 'get_new_number'):
                new_number = self.client.get_new_number(area_code=area_code)
                if new_number:
                    return format_phone_number(new_number)

            raise NotImplementedError(
                "Getting new numbers is not supported by PyTextNow API. "
                "Please add numbers manually through TextNow website."
            )

        except NotImplementedError:
            raise
        except Exception as e:
            raise ConnectionError(f"Failed to get new number: {str(e)}")

    def release_number(self, number: str) -> bool:
        """Release a phone number back to TextNow.

        Args:
            number: Phone number to release

        Returns:
            True if released successfully, False otherwise

        Raises:
            ConnectionError: If unable to release number
        """
        try:
            # Note: PyTextNow may not support releasing numbers via API
            # This is a placeholder for the functionality

            if hasattr(self.client, 'release_number'):
                result = self.client.release_number(format_phone_number(number))
                return result

            raise NotImplementedError(
                "Releasing numbers is not supported by PyTextNow API. "
                "Please remove numbers manually through TextNow website."
            )

        except NotImplementedError:
            raise
        except Exception as e:
            raise ConnectionError(f"Failed to release number: {str(e)}")

    def verify_connection(self) -> bool:
        """Verify the connection to TextNow is working.

        Returns:
            True if connection is valid, False otherwise
        """
        try:
            # Try to get account numbers as a connection test
            self.get_my_numbers()
            return True
        except Exception:
            return False


class TextNowAuthHelper:
    """Helper class for TextNow authentication.

    TextNow uses cookie-based authentication. Users need to:
    1. Log in to TextNow in a browser
    2. Extract the 'connect.sid' cookie value
    3. Provide it to this tool
    """

    @staticmethod
    def get_auth_instructions() -> str:
        """Get instructions for obtaining TextNow authentication credentials.

        Returns:
            Formatted instructions string
        """
        return """
To authenticate with TextNow, you need to extract your session cookie:

1. Open a web browser and go to https://www.textnow.com
2. Log in to your TextNow account
3. Open browser Developer Tools (F12 or Ctrl+Shift+I)
4. Go to the 'Application' or 'Storage' tab
5. Find 'Cookies' → 'https://www.textnow.com'
6. Look for the cookie named 'connect.sid'
7. Copy the entire value of this cookie

The cookie value typically looks like:
  s%3A[long string of characters]

You'll need to provide:
- Your TextNow username/email
- The connect.sid cookie value

Note: The cookie may expire after some time, requiring you to obtain a new one.

WARNING: Keep your cookie value secret! Anyone with this cookie can access your
TextNow account. Never share it or commit it to version control.
"""

    @staticmethod
    def validate_sid_cookie(sid_cookie: str) -> bool:
        """Validate SID cookie format.

        Args:
            sid_cookie: Cookie value to validate

        Returns:
            True if format looks valid, False otherwise
        """
        # Basic validation - should be a long string
        # Typically starts with 's%3A' or 's:'
        if not sid_cookie or len(sid_cookie) < 20:
            return False

        # Check for common patterns
        if sid_cookie.startswith(('s%3A', 's:', 's%253A')):
            return True

        # May also be a raw session ID
        return len(sid_cookie) > 30
