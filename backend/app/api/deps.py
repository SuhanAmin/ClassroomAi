from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.core.database import get_db
from app.core.security import decode_token
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.models.user import User, UserRole
from app.repositories.user_repo import UserRepository
from app.repositories.class_repo import ClassRepository, ClassMemberRepository

security_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Extract and validate the current user from JWT token."""
    payload = decode_token(credentials.credentials)
    if payload is None or payload.get("type") != "access":
        raise UnauthorizedException("Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid token payload")

    repo = UserRepository(db)
    user = await repo.get_by_id(UUID(user_id))
    if not user or not user.is_active:
        raise UnauthorizedException("User not found or inactive")

    return user


def require_role(role: UserRole):
    """Dependency factory that requires a specific user role."""
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role != role:
            raise ForbiddenException(f"This action requires {role.value} role")
        return current_user
    return role_checker


async def verify_class_access(
    class_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Verify the user has access to the specified class (owner or approved member)."""
    class_repo = ClassRepository(db)
    cls = await class_repo.get_by_id(class_id)
    if not cls:
        raise HTTPException(status_code=404, detail="Class not found")

    # Lecturer who owns the class
    if current_user.role == UserRole.LECTURER and cls.lecturer_id == current_user.id:
        return current_user

    # Approved student member
    if current_user.role == UserRole.STUDENT:
        member_repo = ClassMemberRepository(db)
        is_member = await member_repo.is_member(class_id, current_user.id)
        if is_member:
            return current_user

    raise ForbiddenException("You don't have access to this class")


async def get_current_user_or_token(
    token: str = None,
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer(auto_error=False)),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Accept auth from either Bearer header or ?token= query parameter (for browser downloads)."""
    raw_token = None
    if credentials:
        raw_token = credentials.credentials
    elif token:
        raw_token = token

    if not raw_token:
        raise UnauthorizedException("Authentication required")

    payload = decode_token(raw_token)
    if payload is None or payload.get("type") != "access":
        raise UnauthorizedException("Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException("Invalid token payload")

    repo = UserRepository(db)
    user = await repo.get_by_id(UUID(user_id))
    if not user or not user.is_active:
        raise UnauthorizedException("User not found or inactive")

    return user
