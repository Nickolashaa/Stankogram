import pytest
from sqlalchemy import select

from server.config import settings
from server.database.models.messages import Message
from server.dependencies.encryption import get_fernet
from server.services.attachments import AttachmentService
from server.services.base import BasePagination
from server.services.exceptions import ObjectNotFound
from server.services.notifications import NotificationService


async def test_encrypted_replies_order_and_position(db, make):
    user, chat = await make.user(), await make.chat()
    messages = make.messages
    first = await make.message(chat, user, "Привет")
    reply = await make.message(chat, user, reply=first)
    latest = await make.message(chat, user)
    await make.message(await make.chat(), user)
    assert first.created_at == latest.created_at
    assert await messages.get_position(first.id) == 2
    assert await messages.get_position(latest.id) == 0
    assert await messages.count(chat_id=chat.id) == 3
    assert await messages.get_list(
        BasePagination(limit=1, offset=1), chat_ids=[chat.id]
    ) == [reply]
    assert reply.reply_to_message_id == first.id
    for text in ("Привет", "edited"):
        encrypted = await db.scalar(
            select(Message.encrypted_text).where(Message.id == first.id)
        )
        assert encrypted != text
        assert get_fernet().decrypt(encrypted).decode() == text
        if text == "Привет":
            await messages.update(first.id, text="edited")
    await messages.delete(first.id)
    assert (await messages.get(reply.id)).reply_to_message_id is None
    assert await messages.get_or_none(first.id) is None
    with pytest.raises(ObjectNotFound):
        await messages.get(first.id)


@pytest.mark.parametrize(
    "mime,size,thumbnail",
    [
        ("image/jpeg", settings.ATTACHMENT_MAX_IMAGE_SIZE, True),
        ("video/mp4", settings.ATTACHMENT_MAX_VIDEO_SIZE, True),
        ("text/plain", settings.ATTACHMENT_MAX_FILE_SIZE, False),
    ],
)
async def test_attachment_size_boundary_and_keys(db, make, mime, size, thumbnail):
    service = AttachmentService(db)
    user, chat = await make.user(), await make.chat()
    item = await make.attachment(chat, user, mime, size)
    assert item.key.startswith(f"chats/{chat.id}/")
    assert item.thumbnail_key == (item.key + "_thumb" if thumbnail else None)
    message = await make.message(chat, user)
    (attached,) = await service.attach([item.id], message.id, {item.id: 20})
    assert attached.size == 20
    assert await service.get_list(is_attached=True, message_ids=[message.id]) == [
        attached
    ]
    assert not await service.get_list(is_attached=False)
    await service.delete([item.id])
    assert not await service.get_list()


async def test_sync_mentions_preserves_hidden_and_removes_stale(db, make):
    service = NotificationService(db)
    one, two = await make.user(), await make.user()
    message = await make.message(await make.chat(), await make.user())
    await service.sync_for_message(message.id, [one.id, one.id, two.id])
    assert await service.count(message_id=message.id) == 2
    (item,) = await service.get_list(user_id=one.id)
    with pytest.raises(ObjectNotFound):
        await service.hide(item.id, two.id)
    assert await service.count(only_visible=True) == 2
    await service.hide(item.id, one.id)
    await service.sync_for_message(message.id, [one.id])
    assert await service.count(only_visible=True) == 0
    assert await service.count(user_id=one.id) == 1
    await service.sync_for_message(message.id, [])
    assert await service.count() == 0


@pytest.mark.parametrize("missing", ["Chat", "User", "Message"])
async def test_missing_message_relationship_raises_domain_error(db, make, missing):
    chat, user = await make.chat(), await make.user()
    await db.commit()
    with pytest.raises(ObjectNotFound, match=missing):
        await make.messages.create(
            chat_id=-1 if missing == "Chat" else chat.id,
            user_id=-1 if missing == "User" else user.id,
            text="bad",
            reply_to_message_id=-1 if missing == "Message" else None,
        )
    await db.rollback()
    assert await make.messages.count() == 0
