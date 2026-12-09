from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import expression

from ...enums.chats import ChatType
from ..connection import Base
from .auth import User
from .universities import UniversityGroup


class Chat(Base):
    __tablename__ = "chats"

    type: Mapped[ChatType]
    title: Mapped[str | None]
    university_group_id: Mapped[int | None] = mapped_column(
        ForeignKey(UniversityGroup.id, ondelete="CASCADE"),
        unique=True,
    )

    __table_args__ = (
        CheckConstraint(
            "(type = 'UNIVERSITY') = (university_group_id IS NOT NULL)",
            name="ck_chats_university_group_id",
        ),
    )


class ChatParticipant(Base):
    __tablename__ = "chat_participants"

    chat_id: Mapped[int] = mapped_column(ForeignKey(Chat.id, ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    is_admin: Mapped[bool] = mapped_column(server_default=expression.false())
    is_muted: Mapped[bool] = mapped_column(server_default=expression.false())
    last_read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (UniqueConstraint("user_id", "chat_id", name="uq_user_chat"),)
