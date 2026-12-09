from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ..connection import Base
from .auth import User
from .universities import UniversityGroup


class Queue(Base):
    __tablename__ = "queues"

    university_group_id: Mapped[int] = mapped_column(
        ForeignKey(UniversityGroup.id, ondelete="CASCADE"),
    )
    title: Mapped[str]


class QueueMember(Base):
    __tablename__ = "queue_members"

    queue_id: Mapped[int] = mapped_column(ForeignKey(Queue.id, ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(ForeignKey(User.id, ondelete="CASCADE"))
    position: Mapped[int]

    __table_args__ = (UniqueConstraint("queue_id", "user_id", name="uq_queue_user"),)
