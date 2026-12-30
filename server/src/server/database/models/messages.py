from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, func, text
from sqlalchemy.orm import Mapped, mapped_column

from ..connection import Base, Model
from .auth import User
from .chats import Chat


class Message(Base):
    __tablename__ = "messages"

    chat_id: Mapped[int] = mapped_column(ForeignKey(Chat.id, ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    encrypted_text: Mapped[str]
    reply_to_message_id: Mapped[int | None] = mapped_column(
        ForeignKey("messages.id", ondelete="SET NULL"),
    )
    pinned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    __table_args__ = (
        Index(
            "ix_messages_pinned",
            "chat_id",
            "pinned_at",
            "id",
            postgresql_where=text("pinned_at IS NOT NULL"),
        ),
    )


class ChatServiceMessage(Model):
    __tablename__ = "chat_service_messages"
    __table_args__ = (
        Index("ix_chat_service_history", "chat_id", "created_at", "id"),
        Index("ix_chat_service_message_id", "message_id"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey(Chat.id, ondelete="CASCADE"))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.clock_timestamp()
    )
    kind: Mapped[str]
    encrypted_data: Mapped[str]
    message_id: Mapped[int | None] = mapped_column(
        ForeignKey(Message.id, ondelete="SET NULL")
    )
    # Stable grouping keys survive deletion of the queue or roll call.
    queue_id: Mapped[int | None]
    roll_call_id: Mapped[int | None]
