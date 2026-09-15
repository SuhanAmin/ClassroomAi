from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from uuid import UUID
from app.core.database import get_db
from app.api.deps import get_current_user, require_role, verify_class_access
from app.models.user import User, UserRole
from app.models.classroom import MemberStatus
from app.schemas.classroom import (
    ClassCreate, ClassUpdate, ClassResponse, ClassDetailResponse,
    ClassJoinRequest, ClassMemberResponse, MemberActionRequest,
)
from app.services.class_service import ClassService

router = APIRouter(prefix="/classes", tags=["Classes"])


@router.post("", response_model=ClassResponse)
async def create_class(
    data: ClassCreate,
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Create a new class (lecturer only)."""
    service = ClassService(db)
    return await service.create_class(data, current_user)


@router.get("", response_model=List[ClassResponse])
async def list_classes(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List classes for the current user (owned for lecturers, enrolled for students)."""
    service = ClassService(db)
    return await service.get_user_classes(current_user)


@router.get("/{class_id}", response_model=ClassResponse)
async def get_class(
    class_id: UUID,
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """Get class details (requires membership)."""
    service = ClassService(db)
    return await service.get_class_detail(class_id)


@router.put("/{class_id}", response_model=ClassResponse)
async def update_class(
    class_id: UUID,
    data: ClassUpdate,
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Update class details (lecturer owner only)."""
    service = ClassService(db)
    await service.update_class(class_id, data, current_user)
    return await service.get_class_detail(class_id)


@router.post("/join")
async def join_class(
    data: ClassJoinRequest,
    current_user: User = Depends(require_role(UserRole.STUDENT)),
    db: AsyncSession = Depends(get_db),
):
    """Join a class using an invite code (student only)."""
    service = ClassService(db)
    await service.join_class(data.invite_code, current_user)
    return {"message": "Join request submitted. Awaiting approval."}


@router.post("/{class_id}/invite")
async def generate_invite(
    class_id: UUID,
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Generate a new invite code (lecturer owner only)."""
    service = ClassService(db)
    code = await service.generate_new_invite(class_id, current_user)
    return {"invite_code": code}


@router.get("/{class_id}/members", response_model=List[ClassMemberResponse])
async def list_members(
    class_id: UUID,
    status: Optional[MemberStatus] = Query(None),
    current_user: User = Depends(verify_class_access),
    db: AsyncSession = Depends(get_db),
):
    """List class members (with optional status filter)."""
    service = ClassService(db)
    members = await service.get_class_members(class_id, status)
    return [ClassMemberResponse.model_validate(m) for m in members]


@router.put("/{class_id}/members/{member_id}")
async def update_member(
    class_id: UUID,
    member_id: UUID,
    data: MemberActionRequest,
    current_user: User = Depends(require_role(UserRole.LECTURER)),
    db: AsyncSession = Depends(get_db),
):
    """Approve or reject a student (lecturer owner only)."""
    service = ClassService(db)
    await service.update_member_status(class_id, member_id, data.status, current_user)
    return {"message": f"Member status updated to {data.status.value}"}
