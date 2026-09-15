import secrets
import string
from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import NotFoundException, ForbiddenException, ConflictException, BadRequestException
from app.models.user import User, UserRole
from app.models.classroom import MemberStatus
from app.repositories.class_repo import ClassRepository, ClassMemberRepository, InvitationRepository
from app.schemas.classroom import ClassCreate, ClassUpdate, ClassResponse, ClassMemberResponse


def generate_invite_code(length: int = 8) -> str:
    chars = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))


class ClassService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.class_repo = ClassRepository(db)
        self.member_repo = ClassMemberRepository(db)
        self.invite_repo = InvitationRepository(db)

    async def create_class(self, data: ClassCreate, lecturer: User) -> ClassResponse:
        if lecturer.role != UserRole.LECTURER:
            raise ForbiddenException("Only lecturers can create classes")

        invite_code = generate_invite_code()
        cls = await self.class_repo.create(
            name=data.name,
            description=data.description,
            subject=data.subject,
            lecturer_id=lecturer.id,
            invite_code=invite_code,
            voice_profile=data.voice_profile,
        )

        return ClassResponse(
            **{c.name: getattr(cls, c.name) for c in cls.__table__.columns},
            member_count=0,
            lecture_count=0,
        )

    async def get_user_classes(self, user: User) -> List[ClassResponse]:
        if user.role == UserRole.LECTURER:
            classes = await self.class_repo.get_classes_for_lecturer(user.id)
        else:
            classes = await self.class_repo.get_classes_for_student(user.id)

        results = []
        for cls in classes:
            data = await self.class_repo.get_with_counts(cls.id)
            if data:
                results.append(ClassResponse(
                    **{c.name: getattr(data["class"], c.name) for c in data["class"].__table__.columns},
                    member_count=data["member_count"],
                    lecture_count=data["lecture_count"],
                ))
        return results

    async def get_class_detail(self, class_id: UUID) -> ClassResponse:
        data = await self.class_repo.get_with_counts(class_id)
        if not data:
            raise NotFoundException("Class not found")

        cls = data["class"]
        return ClassResponse(
            **{c.name: getattr(cls, c.name) for c in cls.__table__.columns},
            member_count=data["member_count"],
            lecture_count=data["lecture_count"],
        )

    async def update_class(self, class_id: UUID, data: ClassUpdate, user: User):
        cls = await self.class_repo.get_by_id(class_id)
        if not cls:
            raise NotFoundException("Class not found")
        if cls.lecturer_id != user.id:
            raise ForbiddenException("Only the class owner can update it")

        updated = await self.class_repo.update_by_id(
            class_id,
            **data.model_dump(exclude_unset=True),
        )

        # Sync the voice profile JSON on disk if voice_profile is being updated
        if data.voice_profile is not None:
            try:
                from app.ai.voice_service import get_voice_profile, save_voice_profile
                profile = get_voice_profile(str(class_id), db_voice_id=data.voice_profile)
                profile["voice_id"] = data.voice_profile
                save_voice_profile(str(class_id), profile)
            except Exception as e:
                # Don't fail class settings update if voice profile disk write fails
                pass

        return updated

    async def join_class(self, invite_code: str, student: User):
        if student.role != UserRole.STUDENT:
            raise ForbiddenException("Only students can join classes")

        cls = await self.class_repo.get_by_invite_code(invite_code)
        if not cls:
            raise NotFoundException("Invalid invite code")

        existing = await self.member_repo.get_membership(cls.id, student.id)
        if existing:
            raise ConflictException(f"Already {existing.status.value} for this class")

        member = await self.member_repo.create(
            class_id=cls.id,
            student_id=student.id,
            status=MemberStatus.PENDING,
        )
        return member

    async def update_member_status(self, class_id: UUID, member_id: UUID, status: MemberStatus, user: User):
        cls = await self.class_repo.get_by_id(class_id)
        if not cls or cls.lecturer_id != user.id:
            raise ForbiddenException("Only the class owner can manage members")

        member = await self.member_repo.get_by_id(member_id)
        if not member or member.class_id != class_id:
            raise NotFoundException("Member not found")

        return await self.member_repo.update_by_id(member_id, status=status)

    async def get_class_members(self, class_id: UUID, status: Optional[MemberStatus] = None):
        return await self.member_repo.get_members_by_class(class_id, status)

    async def generate_new_invite(self, class_id: UUID, user: User) -> str:
        cls = await self.class_repo.get_by_id(class_id)
        if not cls or cls.lecturer_id != user.id:
            raise ForbiddenException("Only the class owner can generate invites")

        new_code = generate_invite_code()
        await self.class_repo.update_by_id(class_id, invite_code=new_code)
        return new_code
