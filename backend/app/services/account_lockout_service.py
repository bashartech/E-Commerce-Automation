"""
Account lockout service to prevent brute force attacks.
"""
from app.services.redis_service import redis_service
from typing import Optional


class AccountLockoutService:
    """Service for managing account lockout after failed login attempts."""

    MAX_ATTEMPTS = 5
    LOCKOUT_DURATION = 900  # 15 minutes in seconds
    ATTEMPT_WINDOW = 300  # 5 minutes window for counting attempts

    def record_failed_attempt(self, email: str) -> int:
        """
        Record a failed login attempt.

        Returns the current number of failed attempts.
        """
        key = f"login_attempts:{email}"

        # Increment counter
        attempts = redis_service.increment(key, 1)

        if attempts == 1:
            # First attempt, set expiry
            redis_service.expire(key, self.ATTEMPT_WINDOW)

        # If max attempts reached, lock the account
        if attempts >= self.MAX_ATTEMPTS:
            self.lock_account(email)

        return attempts if attempts else 1

    def lock_account(self, email: str):
        """Lock an account for a specified duration."""
        lockout_key = f"account_locked:{email}"
        redis_service.set(lockout_key, "locked", expire=self.LOCKOUT_DURATION)

    def is_account_locked(self, email: str) -> bool:
        """Check if an account is currently locked."""
        lockout_key = f"account_locked:{email}"
        return redis_service.exists(lockout_key)

    def get_remaining_lockout_time(self, email: str) -> Optional[int]:
        """Get remaining lockout time in seconds."""
        if not redis_service.client:
            return None

        lockout_key = f"account_locked:{email}"
        if redis_service.exists(lockout_key):
            try:
                return redis_service.client.ttl(lockout_key)
            except Exception:
                return None
        return None

    def clear_failed_attempts(self, email: str):
        """Clear failed login attempts (called on successful login)."""
        key = f"login_attempts:{email}"
        redis_service.delete(key)

    def get_failed_attempts(self, email: str) -> int:
        """Get current number of failed attempts."""
        key = f"login_attempts:{email}"
        attempts = redis_service.get(key)
        return int(attempts) if attempts else 0

    def get_remaining_attempts(self, email: str) -> int:
        """Get remaining login attempts before lockout."""
        current_attempts = self.get_failed_attempts(email)
        return max(0, self.MAX_ATTEMPTS - current_attempts)


# Global instance
account_lockout_service = AccountLockoutService()
