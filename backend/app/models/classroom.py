import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class MemberStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class Class(Base):
    __tablename__ = "classes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lecturer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    subject = Column(String(255), nullable=True)
    invite_code = Column(String(20), unique=True, nullable=True, index=True)
    is_active = Column(Boolean, default=True)
    voice_profile = Column(String(100), default="en-IN-PrabhatNeural", nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    lecturer = relationship("User", back_populates="classes_owned")
    members = relationship("ClassMember", back_populates="classroom", lazy="selectin", cascade="all, delete-orphan")
    lectures = relationship("Lecture", back_populates="classroom", lazy="selectin", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="classroom", lazy="selectin", cascade="all, delete-orphan")
    embeddings = relationship("EmbeddingMetadata", back_populates="classroom", lazy="selectin", cascade="all, delete-orphan")
    chat_sessions = relationship("ChatSession", back_populates="classroom", lazy="selectin", cascade="all, delete-orphan")
    invitations = relationship("Invitation", back_populates="classroom", lazy="selectin", cascade="all, delete-orphan")


class ClassMember(Base):
    __tablename__ = "class_members"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    class_id = Column(UUID(as_uuid=True), ForeignKey("classes.id", ondelete="CASCADE"), nullable=False)
    student_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    status = Column(SAEnum(MemberStatus), default=MemberStatus.PENDING, nullable=False)
    joined_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    classroom = relationship("Class", back_populates="members")
    student = relationship("User", back_populates="class_memberships")


class Invitation(Base):
    __tablename__ = "invitations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    class_id = Column(UUID(as_uuid=True), ForeignKey("classes.id", ondelete="CASCADE"), nullable=False)
    code = Column(String(20), unique=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    classroom = relationship("Class", back_populates="invitations")
