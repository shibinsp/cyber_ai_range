"""
API Dependencies: Authentication, Rate Limiting, Database
"""
from typing import Optional, Annotated
from datetime import datetime, timedelta

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.core.security import decode_token
from app.db.session import get_db
from app.models.user import User, UserRole, LoginAttempt


oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")


class RateLimiter:
    """Simple in-memory rate limiter (use Redis in production)"""
    _requests: dict = {}

    @classmethod
    def is_allowed(cls, key: str, limit: int = 100, window: int = 60) -> bool:
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=window)

        # Clean old entries
        cls._requests = {
            k: v for k, v in cls._requests.items()
            if v["timestamp"] > window_start
        }

        if key not in cls._requests:
            cls._requests[key] = {"count": 1, "timestamp": now}
            return True

        if cls._requests[key]["count"] >= limit:
            return False

        cls._requests[key]["count"] += 1
        return True


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> User:
    """Get current authenticated user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    # Check token type
    if payload.get("type") != "access":
        raise credentials_exception

    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    # Get user from database
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is deactivated"
        )

    # Check if account is locked
    if user.locked_until and user.locked_until > datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account is locked until {user.locked_until}"
        )

    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)]
) -> User:
    """Ensure user is active"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user


def require_roles(*roles: UserRole):
    """Dependency factory for role-based access control"""
    async def check_roles(
        current_user: Annotated[User, Depends(get_current_user)]
    ) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return check_roles


async def rate_limit(request: Request):
    """Rate limiting dependency"""
    client_ip = request.client.host if request.client else "unknown"
    key = f"{client_ip}:{request.url.path}"

    if not RateLimiter.is_allowed(
        key,
        limit=settings.RATE_LIMIT_REQUESTS,
        window=settings.RATE_LIMIT_WINDOW_SECONDS
    ):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please try again later.",
            headers={"Retry-After": str(settings.RATE_LIMIT_WINDOW_SECONDS)}
        )


async def check_brute_force(
    email: str,
    db: AsyncSession
) -> None:
    """Check for brute force attacks"""
    window_start = datetime.utcnow() - timedelta(minutes=30)

    result = await db.execute(
        select(LoginAttempt)
        .where(
            LoginAttempt.email == email,
            LoginAttempt.success == False,
            LoginAttempt.attempted_at > window_start
        )
    )
    failed_attempts = len(result.scalars().all())

    if failed_attempts >= settings.MAX_LOGIN_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many failed login attempts. Please try again in {settings.LOCKOUT_DURATION_MINUTES} minutes."
        )


# Type aliases for cleaner endpoint signatures
CurrentUser = Annotated[User, Depends(get_current_user)]
ActiveUser = Annotated[User, Depends(get_current_active_user)]
AdminUser = Annotated[User, Depends(require_roles(UserRole.ADMIN))]
AnalystUser = Annotated[User, Depends(require_roles(UserRole.ADMIN, UserRole.ANALYST))]
DB = Annotated[AsyncSession, Depends(get_db)]
