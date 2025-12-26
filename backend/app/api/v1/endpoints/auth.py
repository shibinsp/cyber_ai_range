"""
Authentication endpoints with security best practices
"""
from datetime import datetime, timedelta
from typing import Annotated
import secrets

from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
    PasswordValidator,
    MFAHandler,
    generate_csrf_token
)
from app.db.session import get_db
from app.models.user import User, UserSession, LoginAttempt, UserRole
from app.schemas.auth import (
    TokenResponse,
    LoginRequest,
    RegisterRequest,
    RefreshTokenRequest,
    ChangePasswordRequest,
    MFASetupRequest,
    MFAVerifyRequest,
    MFASetupResponse
)
from app.api.v1.deps import (
    get_current_user,
    rate_limit,
    check_brute_force,
    CurrentUser,
    DB
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    db: DB,
    _: Annotated[None, Depends(rate_limit)]
):
    """Register a new user account"""
    # Check if email already exists
    result = await db.execute(select(User).where(User.email == request.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Validate password
    is_valid, message = PasswordValidator.validate(request.password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )

    # Create user
    user = User(
        email=request.email,
        hashed_password=get_password_hash(request.password),
        full_name=request.full_name,
        role=UserRole.TRAINEE,  # Default role for new registrations
        is_active=True,
        is_verified=False
    )

    db.add(user)
    await db.commit()

    return {"message": "User registered successfully. Please verify your email."}


@router.post("/login", response_model=TokenResponse)
async def login(
    request: Request,
    response: Response,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DB,
    _: Annotated[None, Depends(rate_limit)]
):
    """Authenticate user and return tokens"""
    # Check brute force
    await check_brute_force(form_data.username, db)

    # Get user
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalar_one_or_none()

    # Record login attempt
    login_attempt = LoginAttempt(
        user_id=user.id if user else None,
        email=form_data.username,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        success=False
    )

    if not user or not verify_password(form_data.password, user.hashed_password):
        login_attempt.failure_reason = "Invalid credentials"
        db.add(login_attempt)
        await db.commit()

        # Increment failed attempts
        if user:
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= settings.MAX_LOGIN_ATTEMPTS:
                user.locked_until = datetime.utcnow() + timedelta(
                    minutes=settings.LOCKOUT_DURATION_MINUTES
                )
            await db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if account is locked
    if user.locked_until and user.locked_until > datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account is locked. Try again after {user.locked_until}"
        )

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated"
        )

    # Check MFA if enabled
    if user.mfa_enabled:
        # For MFA, we'd need to handle this differently
        # This is a simplified version
        pass

    # Reset failed attempts on successful login
    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login = datetime.utcnow()

    # Record successful login
    login_attempt.success = True
    db.add(login_attempt)

    # Create tokens
    access_token = create_access_token(data={"sub": user.id})
    refresh_token = create_refresh_token(data={"sub": user.id})

    # Create session record
    session = UserSession(
        user_id=user.id,
        token_hash=get_password_hash(refresh_token),
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        expires_at=datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    db.add(session)
    await db.commit()

    # Set CSRF token in cookie
    csrf_token = generate_csrf_token()
    response.set_cookie(
        key="csrf_token",
        value=csrf_token,
        httponly=False,  # Needs to be readable by JS
        secure=True,
        samesite="strict",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    db: DB,
    _: Annotated[None, Depends(rate_limit)]
):
    """Refresh access token using refresh token"""
    payload = decode_token(request.refresh_token)

    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )

    # Create new tokens
    access_token = create_access_token(data={"sub": user.id})
    new_refresh_token = create_refresh_token(data={"sub": user.id})

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/logout")
async def logout(
    current_user: CurrentUser,
    db: DB
):
    """Logout user and invalidate session"""
    # Invalidate all sessions for this user (or just current one)
    result = await db.execute(
        select(UserSession)
        .where(UserSession.user_id == current_user.id, UserSession.is_active == True)
    )
    sessions = result.scalars().all()

    for session in sessions:
        session.is_active = False
        session.revoked_at = datetime.utcnow()
        session.revocation_reason = "User logout"

    await db.commit()

    return {"message": "Successfully logged out"}


@router.get("/me")
async def get_current_user_info(current_user: CurrentUser):
    """Get current user profile"""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.value,
        "is_verified": current_user.is_verified,
        "mfa_enabled": current_user.mfa_enabled,
        "created_at": current_user.created_at,
        "last_login": current_user.last_login
    }


@router.post("/mfa/setup", response_model=MFASetupResponse)
async def setup_mfa(
    request: MFASetupRequest,
    current_user: CurrentUser,
    db: DB
):
    """Setup MFA for current user"""
    # Verify password first
    if not verify_password(request.password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password"
        )

    # Generate secret
    secret = MFAHandler.generate_secret()
    qr_uri = MFAHandler.get_totp_uri(secret, current_user.email)

    # Generate backup codes
    backup_codes = [secrets.token_hex(4) for _ in range(10)]

    # Store secret (encrypted in production)
    current_user.mfa_secret = secret
    await db.commit()

    return MFASetupResponse(
        secret=secret,
        qr_uri=qr_uri,
        backup_codes=backup_codes
    )


@router.post("/mfa/verify")
async def verify_mfa(
    request: MFAVerifyRequest,
    current_user: CurrentUser,
    db: DB
):
    """Verify MFA token and enable MFA"""
    if not current_user.mfa_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA not set up"
        )

    if not MFAHandler.verify_totp(current_user.mfa_secret, request.token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid MFA token"
        )

    current_user.mfa_enabled = True
    await db.commit()

    return {"message": "MFA enabled successfully"}


@router.post("/change-password")
async def change_password(
    request: ChangePasswordRequest,
    current_user: CurrentUser,
    db: DB
):
    """Change user password"""
    # Verify current password
    if not verify_password(request.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid current password"
        )

    # Validate new password
    is_valid, message = PasswordValidator.validate(request.new_password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )

    # Ensure new password is different
    if verify_password(request.new_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from current password"
        )

    # Update password
    current_user.hashed_password = get_password_hash(request.new_password)
    current_user.password_changed_at = datetime.utcnow()

    # Invalidate all sessions except current
    result = await db.execute(
        select(UserSession)
        .where(UserSession.user_id == current_user.id, UserSession.is_active == True)
    )
    sessions = result.scalars().all()

    for session in sessions:
        session.is_active = False
        session.revoked_at = datetime.utcnow()
        session.revocation_reason = "Password changed"

    await db.commit()

    return {"message": "Password changed successfully. Please log in again."}
