from typing import Optional, List
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.classroom import Class, ClassMember, Invitation, MemberStatus
from app.models.user import UserRole
from app.repositories.base import BaseRepository


class ClassRepository(BaseRepository[Class]):
    def __init__(self, session: AsyncSession):
        super().__init__(Class, session)

    async def get_by_invite_code(self, code: str) -> Optional[Class]:
        result = await self.session.execute(
            select(Class).where(Class.invite_code == code)
        )
        return result.scalar_one_or_none()

    async def get_classes_for_lecturer(self, lecturer_id: UUID) -> List[Class]:
        result = await self.session.execute(
            select(Class)
            .where(Class.lecturer_id == lecturer_id)
            .order_by(Class.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_classes_for_student(self, student_id: UUID) -> List[Class]:
        result = await self.session.execute(
            select(Class)
            .join(ClassMember, ClassMember.class_id == Class.id)
            .where(
                ClassMember.student_id == student_id,
                ClassMember.status == MemberStatus.APPROVED,
            )
            .order_by(Class.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_with_counts(self, class_id: UUID) -> Optional[dict]:
        cls = await self.get_by_id(class_id)
        if not cls:
            return None

        member_count_result = await self.session.execute(
            select(func.count(ClassMember.id))
            .where(ClassMember.class_id == class_id, ClassMember.status == MemberStatus.APPROVED)
        )
        member_count = member_count_result.scalar() or 0

        from app.models.lecture import Lecture
        lecture_count_result = await self.session.execute(
            select(func.count(Lecture.id)).where(Lecture.class_id == class_id)
        )
        lecture_count = lecture_count_result.scalar() or 0

        return {
            "class": cls,
            "member_count": member_count,
            "lecture_count": lecture_count,
        }


class ClassMemberRepository(BaseRepository[ClassMember]):
    def __init__(self, session: AsyncSession):
        super().__init__(ClassMember, session)

    async def get_membership(self, class_id: UUID, student_id: UUID) -> Optional[ClassMember]:
        result = await self.session.execute(
            select(ClassMember).where(
                ClassMember.class_id == class_id,
                ClassMember.student_id == student_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_members_by_class(self, class_id: UUID, status: Optional[MemberStatus] = None) -> List[ClassMember]:
        query = select(ClassMember).options(
            selectinload(ClassMember.student)
        ).where(ClassMember.class_id == class_id)

        if status:
            query = query.where(ClassMember.status == status)

        result = await self.session.execute(query.order_by(ClassMember.joined_at.desc()))
        return list(result.scalars().all())

    async def is_member(self, class_id: UUID, user_id: UUID) -> bool:
        member = await self.get_membership(class_id, user_id)
        return member is not None and member.status == MemberStatus.APPROVED


class InvitationRepository(BaseRepository[Invitation]):
    def __init__(self, session: AsyncSession):
        super().__init__(Invitation, session)

    async def get_by_code(self, code: str) -> Optional[Invitation]:
        result = await self.session.execute(
            select(Invitation).where(Invitation.code == code, Invitation.is_active == True)
        )
        return result.scalar_one_or_none()

    async def get_active_by_class(self, class_id: UUID) -> List[Invitation]:
        result = await self.session.execute(
            select(Invitation).where(
                Invitation.class_id == class_id,
                Invitation.is_active == True,
            )
        )
        return list(result.scalars().all())
