from datetime import UTC, datetime, timedelta
from functools import cache
from itertools import count

from sqlalchemy.ext.asyncio import AsyncSession

from server.database.models.auth import Student, User
from server.dependencies.encryption import get_fernet
from server.enums.chats import ChatType
from server.enums.users import UserRole
from server.services.attachments import AttachmentService
from server.services.auth import AuthService
from server.services.auth.schemas import UserResponse
from server.services.chats import ChatService
from server.services.chats.participants import ChatParticipantService
from server.services.messages import MessageService
from server.services.queues import QueueService
from server.services.roll_calls import RollCallService
from server.services.universities import UniversityGroupService

PASSWORD = "Test1234"


@cache
def _password_hash():
    return AuthService._hash_password(PASSWORD)


class Factory:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.sequence = count(1)
        self.chats = ChatService(db)
        self.participants = ChatParticipantService(db, self.chats)
        self.messages = MessageService(db, get_fernet())

    async def user(self, *, group=None, **values):
        i = next(self.sequence)
        fields = dict(
            name=f"Name{i}",
            surname="Smith",
            email=f"user{i}@example.com",
            role=UserRole.STUDENT,
            hashed_password=_password_hash(),
        )
        instance = User(**(fields | values))
        instance.student = (
            Student(university_group_id=group.id if group else None)
            if instance.role == UserRole.STUDENT
            else None
        )
        self.db.add(instance)
        await self.db.flush()
        return UserResponse.model_validate(instance)

    async def admin(self):
        return await self.user(is_admin=True, role=UserRole.TEACHER)

    async def group(self, title=None):
        return await UniversityGroupService(self.db).create(
            title or f"Group {next(self.sequence)}"
        )

    async def chat(self, *, group=None, private=False, title="Chat"):
        if private:
            return await self.chats.create(type=ChatType.PRIVATE, title=None)
        if group:
            return await self.chats.create(
                type=ChatType.UNIVERSITY, title=title, university_group_id=group.id
            )
        return await self.chats.create(type=ChatType.PUBLIC, title=title)

    async def participant(self, chat, user, *, admin=False, muted=False):
        return await self.participants.create(
            chat_id=chat.id, user_id=user.id, is_admin=admin, is_muted=muted
        )

    async def message(self, chat, user, text="Hello", reply=None):
        return await self.messages.create(
            chat_id=chat.id,
            user_id=user.id,
            text=text,
            reply_to_message_id=reply.id if reply else None,
        )

    async def attachment(self, chat, user, mime="text/plain", size=12):
        return await AttachmentService(self.db).create(
            chat_id=chat.id, user_id=user.id, name="file", content_type=mime, size=size
        )

    async def queue(self, group):
        return await QueueService(self.db).create(group.id, "Lab")

    async def roll_call(self, message):
        return await RollCallService(self.db).create(
            message.id, datetime.now(UTC) + timedelta(hours=1)
        )
