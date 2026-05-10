from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, field_validator
from app.database import get_db
from app.models.user import User
from app.services.auth_service import verify_password, get_password_hash
from app.services.token_service import token_service
from app.services.account_lockout_service import account_lockout_service
from app.middleware.auth import get_current_user
from app.middleware.rate_limit import limiter
from app.config.settings import settings
from app.utils.sanitizer import sanitize_text, sanitize_email, sanitize_phone
import re

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: str | None = None

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        """Validate password strength."""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one number')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.SIGNUP_RATE_LIMIT)
def signup(request: Request, signup_request: SignupRequest, db: Session = Depends(get_db)):
    """
    Register a new user account.

    - **email**: Valid email address (must be unique)
    - **password**: Strong password (min 8 chars, uppercase, lowercase, number, special char)
    - **full_name**: User's full name
    - **phone**: Optional phone number

    Returns JWT access token, refresh token, and user information.

    Rate limit: 3 requests per minute per IP
    """
    # Sanitize inputs
    clean_email = sanitize_email(signup_request.email)
    clean_full_name = sanitize_text(signup_request.full_name)
    clean_phone = sanitize_phone(signup_request.phone) if signup_request.phone else None

    # Check if user already exists
    existing_user = db.query(User).filter(User.email == clean_email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user
    hashed_password = get_password_hash(signup_request.password)
    new_user = User(
        email=clean_email,
        password_hash=hashed_password,
        full_name=clean_full_name,
        phone=clean_phone
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Generate token pair (access + refresh)
    tokens = token_service.create_token_pair(
        user_id=str(new_user.id),
        email=new_user.email,
        is_admin=new_user.is_admin
    )

    return {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "token_type": "bearer",
        "user": {
            "id": str(new_user.id),
            "email": new_user.email,
            "full_name": new_user.full_name,
            "phone": new_user.phone
        }
    }


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.LOGIN_RATE_LIMIT)
def login(request: Request, login_request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login with email and password.

    - **email**: Registered email address
    - **password**: User password

    Returns JWT access token, refresh token, and user information.

    Rate limit: 5 requests per minute per IP
    Account lockout: 5 failed attempts = 15 minute lockout
    """
    # Sanitize email input
    clean_email = sanitize_email(login_request.email)

    # Check if account is locked
    if account_lockout_service.is_account_locked(clean_email):
        remaining_time = account_lockout_service.get_remaining_lockout_time(clean_email)
        minutes = remaining_time // 60 if remaining_time else 15
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account temporarily locked due to too many failed login attempts. Please try again in {minutes} minutes."
        )

    # Find user by email
    user = db.query(User).filter(User.email == clean_email).first()
    if not user:
        # Record failed attempt even if user doesn't exist (prevent user enumeration)
        account_lockout_service.record_failed_attempt(clean_email)
        remaining = account_lockout_service.get_remaining_attempts(clean_email)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid email or password. {remaining} attempts remaining before account lockout."
        )

    # Verify password
    if not verify_password(login_request.password, user.password_hash):
        # Record failed attempt
        attempts = account_lockout_service.record_failed_attempt(clean_email)
        remaining = account_lockout_service.get_remaining_attempts(clean_email)

        if remaining > 0:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid email or password. {remaining} attempts remaining before account lockout."
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account locked due to too many failed login attempts. Please try again in 15 minutes."
            )

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )

    # Clear failed attempts on successful login
    account_lockout_service.clear_failed_attempts(clean_email)

    # Generate token pair (access + refresh)
    tokens = token_service.create_token_pair(
        user_id=str(user.id),
        email=user.email,
        is_admin=user.is_admin
    )

    return {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "phone": user.phone
        }
    }


@router.get("/me")
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user information.

    Requires valid JWT token in Authorization header.
    """
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "full_name": current_user.full_name,
        "phone": current_user.phone,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None
    }


@router.post("/refresh")
def refresh_access_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """
    Get a new access token using refresh token.

    - **refresh_token**: Valid refresh token

    Returns new access token and refresh token (token rotation).
    """
    # Verify refresh token
    payload = token_service.verify_refresh_token(request.refresh_token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )

    user_id = payload.get("sub")

    # Get user from database
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    # Revoke old refresh token
    token_service.revoke_refresh_token(request.refresh_token)

    # Generate new token pair (token rotation)
    tokens = token_service.create_token_pair(
        user_id=str(user.id),
        email=user.email,
        is_admin=user.is_admin
    )

    return {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "token_type": "bearer"
    }


@router.post("/logout")
def logout(request: RefreshTokenRequest, current_user: User = Depends(get_current_user)):
    """
    Logout user by revoking refresh token.

    - **refresh_token**: Refresh token to revoke

    Requires valid access token in Authorization header.
    """
    # Revoke the refresh token
    token_service.revoke_refresh_token(request.refresh_token)

    return {"message": "Logged out successfully"}


@router.post("/logout-all")
def logout_all_devices(current_user: User = Depends(get_current_user)):
    """
    Logout from all devices by revoking all refresh tokens.

    Requires valid access token in Authorization header.
    """
    # Revoke all refresh tokens for this user
    token_service.revoke_all_user_tokens(str(current_user.id))

    return {"message": "Logged out from all devices successfully"}
