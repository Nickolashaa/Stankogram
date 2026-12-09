from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ..connection import Base
from .auth import User
from .messages import Message


class RollCall(Base):
    __tablename__ = "roll_calls"

    message_id: Mapped[int] = mapped_column(
        ForeignKey(Message.id, ondelete="CASCADE"),
        unique=True,
    )
    deadline: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class RollCallMark(Base):
    __tablename__ = "roll_call_marks"

    roll_call_id: Mapped[int] = mapped_column(
        ForeignKey(RollCall.id, ondelete="CASCADE")
    )
    user_id: Mapped[int] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))

    __table_args__ = (
        UniqueConstraint("roll_call_id", "user_id", name="uq_roll_call_user"),
    )
