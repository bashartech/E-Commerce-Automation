import bleach
from typing import Optional


class InputSanitizer:
    """Sanitize user input to prevent XSS attacks."""

    # Allowed HTML tags for rich text content (e.g., product descriptions)
    ALLOWED_TAGS = [
        'p', 'br', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'ul', 'ol', 'li', 'a', 'blockquote', 'code', 'pre'
    ]

    # Allowed HTML attributes
    ALLOWED_ATTRIBUTES = {
        'a': ['href', 'title'],
        'img': ['src', 'alt', 'title'],
    }

    # Allowed URL protocols
    ALLOWED_PROTOCOLS = ['http', 'https', 'mailto']

    @staticmethod
    def sanitize_html(text: Optional[str], allow_tags: bool = False) -> Optional[str]:
        """
        Sanitize HTML content.

        Args:
            text: The text to sanitize
            allow_tags: If True, allow safe HTML tags. If False, strip all tags.

        Returns:
            Sanitized text or None if input is None
        """
        if text is None:
            return None

        if not isinstance(text, str):
            text = str(text)

        if allow_tags:
            # Allow safe HTML tags for rich content
            return bleach.clean(
                text,
                tags=InputSanitizer.ALLOWED_TAGS,
                attributes=InputSanitizer.ALLOWED_ATTRIBUTES,
                protocols=InputSanitizer.ALLOWED_PROTOCOLS,
                strip=True
            )
        else:
            # Strip all HTML tags for plain text fields
            return bleach.clean(text, tags=[], strip=True)

    @staticmethod
    def sanitize_text(text: Optional[str]) -> Optional[str]:
        """
        Sanitize plain text by removing all HTML tags.

        Args:
            text: The text to sanitize

        Returns:
            Sanitized text with all HTML removed
        """
        return InputSanitizer.sanitize_html(text, allow_tags=False)

    @staticmethod
    def sanitize_rich_text(text: Optional[str]) -> Optional[str]:
        """
        Sanitize rich text content, allowing safe HTML tags.

        Args:
            text: The rich text to sanitize

        Returns:
            Sanitized text with safe HTML tags preserved
        """
        return InputSanitizer.sanitize_html(text, allow_tags=True)

    @staticmethod
    def sanitize_url(url: Optional[str]) -> Optional[str]:
        """
        Sanitize URL to prevent javascript: and data: protocols.

        Args:
            url: The URL to sanitize

        Returns:
            Sanitized URL or None if invalid
        """
        if url is None:
            return None

        if not isinstance(url, str):
            url = str(url)

        # Remove whitespace
        url = url.strip()

        # Check for dangerous protocols
        dangerous_protocols = ['javascript:', 'data:', 'vbscript:', 'file:']
        url_lower = url.lower()

        for protocol in dangerous_protocols:
            if url_lower.startswith(protocol):
                return None

        return url

    @staticmethod
    def sanitize_email(email: Optional[str]) -> Optional[str]:
        """
        Sanitize email address.

        Args:
            email: The email to sanitize

        Returns:
            Sanitized email in lowercase
        """
        if email is None:
            return None

        if not isinstance(email, str):
            email = str(email)

        # Remove whitespace and convert to lowercase
        email = email.strip().lower()

        # Remove any HTML tags
        email = bleach.clean(email, tags=[], strip=True)

        return email

    @staticmethod
    def sanitize_phone(phone: Optional[str]) -> Optional[str]:
        """
        Sanitize phone number.

        Args:
            phone: The phone number to sanitize

        Returns:
            Sanitized phone number
        """
        if phone is None:
            return None

        if not isinstance(phone, str):
            phone = str(phone)

        # Remove HTML tags
        phone = bleach.clean(phone, tags=[], strip=True)

        # Remove extra whitespace
        phone = phone.strip()

        return phone


# Convenience functions
def sanitize_text(text: Optional[str]) -> Optional[str]:
    """Sanitize plain text (removes all HTML)."""
    return InputSanitizer.sanitize_text(text)


def sanitize_rich_text(text: Optional[str]) -> Optional[str]:
    """Sanitize rich text (allows safe HTML tags)."""
    return InputSanitizer.sanitize_rich_text(text)


def sanitize_url(url: Optional[str]) -> Optional[str]:
    """Sanitize URL."""
    return InputSanitizer.sanitize_url(url)


def sanitize_email(email: Optional[str]) -> Optional[str]:
    """Sanitize email address."""
    return InputSanitizer.sanitize_email(email)


def sanitize_phone(phone: Optional[str]) -> Optional[str]:
    """Sanitize phone number."""
    return InputSanitizer.sanitize_phone(phone)
