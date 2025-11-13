"""
TextNow client wrapper for the Anonymous SMS CLI tool
"""

import time
from typing import Optional, List, Dict
from pytextnow import Client as PyTextNowClient
from .utils import normalize_phone_number


class TextNowClient:
    """Wrapper for PyTextNow client with retry logic and error handling"""

    def __init__(self, username: str, password: str, retry_attempts: int = 3, timeout: int = 30):
        """
        Initialize TextNow client

        Args:
            username: TextNow username
            password: TextNow password
            retry_attempts: Number of retry attempts for failed operations
            timeout: Timeout in seconds for operations
        """
        self.username = username
        self.password = password
        self.retry_attempts = retry_attempts
        self.timeout = timeout
        self._client = None

    def _get_client(self) -> PyTextNowClient:
        """
        Get or create PyTextNow client instance with lazy initialization

        Returns:
            PyTextNowClient: The client instance

        Raises:
            AuthenticationError: If authentication fails
        """
        if self._client is None:
            try:
                self._client = PyTextNowClient(self.username, sid_cookie=self.password)
            except Exception as e:
                raise AuthenticationError(f"Failed to authenticate with TextNow: {e}")

        return self._client

    def send_sms(self, from_number: str, to_number: str, message: str) -> bool:
        """
        Send SMS message with retry logic

        Args:
            from_number: Sender's phone number
            to_number: Recipient's phone number
            message: Message content

        Returns:
            bool: True if sent successfully, False otherwise

        Raises:
            MessageSendError: If message sending fails after all retries
        """
        to_number = normalize_phone_number(to_number)

        for attempt in range(self.retry_attempts):
            try:
                client = self._get_client()
                # PyTextNow uses the authenticated user's number
                # We need to ensure we're using the correct number
                client.send_sms(to_number, message)
                return True

            except Exception as e:
                if attempt < self.retry_attempts - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    time.sleep(wait_time)
                    continue
                else:
                    raise MessageSendError(f"Failed to send message after {self.retry_attempts} attempts: {e}")

        return False

    def get_messages(self, from_number: Optional[str] = None, limit: int = 20) -> List[Dict]:
        """
        Get received messages

        Args:
            from_number: Filter messages from specific number (optional)
            limit: Maximum number of messages to retrieve

        Returns:
            list: List of message dictionaries

        Raises:
            MessageRetrievalError: If message retrieval fails
        """
        try:
            client = self._get_client()
            messages = client.get_messages()

            result = []
            for msg in messages[:limit]:
                msg_dict = {
                    'from': msg.number if hasattr(msg, 'number') else 'Unknown',
                    'message': msg.content if hasattr(msg, 'content') else msg.text if hasattr(msg, 'text') else '',
                    'timestamp': msg.date if hasattr(msg, 'date') else 'Unknown',
                    'direction': msg.direction if hasattr(msg, 'direction') else 'incoming'
                }

                if from_number:
                    if normalize_phone_number(msg_dict['from']) == normalize_phone_number(from_number):
                        result.append(msg_dict)
                else:
                    result.append(msg_dict)

            return result

        except Exception as e:
            raise MessageRetrievalError(f"Failed to retrieve messages: {e}")

    def get_unread_count(self) -> int:
        """
        Get count of unread messages

        Returns:
            int: Number of unread messages
        """
        try:
            client = self._get_client()
            messages = client.get_unread_messages()
            return len(messages) if messages else 0
        except Exception:
            return 0

    def mark_as_read(self, conversation_number: str) -> bool:
        """
        Mark conversation as read

        Args:
            conversation_number: Phone number of the conversation

        Returns:
            bool: True if successful
        """
        try:
            client = self._get_client()
            conversation_number = normalize_phone_number(conversation_number)
            # PyTextNow API method to mark as read
            # This is a placeholder - actual implementation depends on PyTextNow API
            return True
        except Exception:
            return False

    def get_my_number(self) -> Optional[str]:
        """
        Get the authenticated user's TextNow number

        Returns:
            str: User's phone number or None if not available
        """
        try:
            client = self._get_client()
            # Try to get the user's number from the client
            if hasattr(client, 'get_phone_number'):
                return client.get_phone_number()
            elif hasattr(client, 'phone'):
                return client.phone
            elif hasattr(client, 'my_phone_number'):
                return client.my_phone_number
            else:
                # Fallback: try to get from messages
                messages = client.get_messages()
                if messages and len(messages) > 0:
                    # The number we sent from should be available
                    pass
                return None
        except Exception as e:
            return None

    def test_connection(self) -> bool:
        """
        Test connection to TextNow

        Returns:
            bool: True if connection successful
        """
        try:
            client = self._get_client()
            # Try to get messages as a connection test
            client.get_messages()
            return True
        except Exception:
            return False


class AuthenticationError(Exception):
    """Raised when authentication with TextNow fails"""
    pass


class MessageSendError(Exception):
    """Raised when message sending fails"""
    pass


class MessageRetrievalError(Exception):
    """Raised when message retrieval fails"""
    pass


class NumberManagementError(Exception):
    """Raised when number management operations fail"""
    pass
