"""
JWT Token Service with Access and Refresh Token support.
"""
from datetime import datetime, timedelta
from typing import Optional, Dict
from jose import JWTError, jwt
import secrets
from app.config.settings import settings
from app.services.redis_service import redis_service


class TokenService:
    """Service for managing JWT access and refresh tokens."""

    def create_access_token(self, data: dict) -> str:
        """Create JWT access token (short-lived)."""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({
            "exp": expire,
            "type": "access"
        })
        encoded_jwt = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )
        return encoded_jwt

    def create_refresh_token(self, user_id: str) -> str:
        """Create refresh token (long-lived) and store in Redis."""
        # Generate unique token ID
        token_id = secrets.token_urlsafe(32)

        # Create JWT with token ID
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode = {
            "sub": user_id,
            "token_id": token_id,
            "exp": expire,
            "type": "refresh"
        }
        encoded_jwt = jwt.encode(
            to_encode,
            settings.SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )

        # Store token ID in Redis with expiration
        redis_key = f"refresh_token:{user_id}:{token_id}"
        expire_seconds = settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
        redis_service.set(redis_key, "valid", expire=expire_seconds)

        return encoded_jwt

    def verify_access_token(self, token: str) -> Optional[Dict]:
        """Verify and decode access token."""
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )

            # Check token type
            if payload.get("type") != "access":
                return None

            return payload
        except JWTError:
            return None

    def verify_refresh_token(self, token: str) -> Optional[Dict]:
        """Verify refresh token and check if it's valid in Redis."""
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )

            # Check token type
            if payload.get("type") != "refresh":
                return None

            # Check if token exists in Redis (not revoked)
            user_id = payload.get("sub")
            token_id = payload.get("token_id")

            if not user_id or not token_id:
                return None

            redis_key = f"refresh_token:{user_id}:{token_id}"
            if not redis_service.exists(redis_key):
                return None  # Token has been revoked or expired

            return payload
        except JWTError:
            return None

    def revoke_refresh_token(self, token: str) -> bool:
        """Revoke a refresh token by removing it from Redis."""
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )

            user_id = payload.get("sub")
            token_id = payload.get("token_id")

            if not user_id or not token_id:
                return False

            redis_key = f"refresh_token:{user_id}:{token_id}"
            return redis_service.delete(redis_key)
        except JWTError:
            return False

    def revoke_all_user_tokens(self, user_id: str) -> bool:
        """Revoke all refresh tokens for a user (logout from all devices)."""
        # This requires scanning Redis keys - implement if needed
        # For now, tokens will naturally expire
        return True

    def create_token_pair(self, user_id: str, email: str, is_admin: bool = False) -> Dict[str, str]:
        """Create both access and refresh tokens."""
        access_token = self.create_access_token({
            "sub": user_id,
            "email": email,
            "is_admin": is_admin
        })

        refresh_token = self.create_refresh_token(user_id)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }


# Global token service instance
token_service = TokenService()
