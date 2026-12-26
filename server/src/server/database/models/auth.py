from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Index, func
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import expression

from ...enums.users import UserRole
from ..connection import Base, Model
from .universities import UniversityGroup


class CancelledToken(Base):
    __tablename__ = "cancelled_tokens"

    jti: Mapped[UUID] = mapped_column(unique=True)


class User(Base):
    __tablename__ = "users"
    __mapper_args__ = {"eager_defaults": True}

    name: Mapped[str]
    surname: Mapped[str]
    patronymic: Mapped[str | None]

    email: Mapped[str] = mapped_column(unique=True)
    hashed_password: Mapped[str]

    role: Mapped[UserRole]
    is_admin: Mapped[bool] = mapped_column(
        server_default=expression.false(),
    )
    is_blocked: Mapped[bool] = mapped_column(
        server_default=expression.false(),
    )

    last_online_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )

    student: Mapped[Student | None] = relationship(
        lazy="joined", cascade="all, delete-orphan", passive_deletes=True
    )

    @hybrid_property
    def full_name(self) -> str:
        return f"{self.surname} {self.name} {self.patronymic or ''}".strip()

    @full_name.expression
    def full_name(cls):
        return func.trim(
            cls.surname + " " + cls.name + " " + func.coalesce(cls.patronymic, "")
        )


class Student(Model):
    __tablename__ = "students"
    __table_args__ = (Index("ix_students_university_group_id", "university_group_id"),)

    user_id: Mapped[int] = mapped_column(
        ForeignKey(User.id, ondelete="CASCADE"), primary_key=True
    )
    university_group_id: Mapped[int | None] = mapped_column(
        ForeignKey(UniversityGroup.id, ondelete="SET NULL"),
    )
