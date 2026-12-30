import pytest
from sqlalchemy import func, select

from server.database.models.messages import ChatServiceMessage, Message
from server.database.models.notifications import Notification
from tests.helpers.websocket import receive
from tests.integration.graphql.test_events import live_events


async def history(api, user, chat, limit=100, offset=0):
    return await api.query(
        f"chatHistory(chatId:{chat.id},pagination:{{limit:{limit},offset:{offset}}})"
        """{count items {
          __typename ... on Message {id text pinnedAt}
          ... on ChatServiceMessage {
            id kind actor target messageId queueId rollCallId title previousTitle
            amount fromPosition toPosition
          }
        }}""",
        user,
    )


async def pin(api, user, message, *, remove=False, denied=False):
    action = "unpinMessage" if remove else "pinMessage"
    return await api.mutate(
        f"{action}(messageId:{message.id}) {{id pinnedAt updatedAt}}",
        user,
        error="cannot pin" if denied else None,
    )


@pytest.mark.parametrize("kind", ["private", "public", "university"])
async def test_pin_permissions_and_idempotence(api, make, kind):
    group = await make.group() if kind == "university" else None
    chat = await make.chat(group=group, private=kind == "private")
    owner, peer, outsider = (
        await make.user(group=group),
        await make.user(group=group),
        await make.admin(),
    )
    await make.participant(chat, owner, admin=kind != "private")
    await make.participant(chat, peer)
    message = await make.message(chat, peer)
    await api.query(
        f"chatHistory(chatId:{chat.id}) {{count}}",
        outsider,
        error="not chat participant",
    )
    for remove in (False, True):
        await pin(api, outsider, message, remove=remove, denied=True)
        if kind != "private":
            await pin(api, peer, message, remove=remove, denied=True)
        actor = peer if kind == "private" and remove else owner
        first = await pin(api, actor, message, remove=remove)
        assert bool(first["pinnedAt"]) != remove
        assert first == await pin(api, actor, message, remove=remove)
    await make.participants.update(chat_id=chat.id, user_id=owner.id, is_muted=True)
    await pin(api, owner, message, denied=True)
    entries = (await history(api, peer, chat))["items"]
    assert [row.get("kind") for row in entries] == ["UNPIN", "PIN", None]
    assert entries[0]["id"] < 0
    await api.send(
        peer, chat.id, replyToMessageId=entries[0]["id"], expect="ObjectNotFoundError"
    )


async def test_history_pages_positions_deletion_and_isolation(api, db, make):
    chat, owner = await make.chat(), await make.user()
    await make.participant(chat, owner, admin=True)
    old = await make.message(chat, owner)
    new = await make.message(chat, owner, reply=old)
    await pin(api, owner, new)
    await pin(api, owner, old)
    assert (await make.messages.get(old.id)).updated_at == old.updated_at
    assert (await db.scalar(select(func.count()).select_from(Message))) == 2
    assert (await db.scalar(select(func.count()).select_from(Notification))) == 0
    encrypted = await db.scalar(select(ChatServiceMessage.encrypted_data))
    assert owner.name not in encrypted
    assert await api.query(f"messagePosition(messageId:{old.id})", owner) == 1
    assert (
        await api.query(
            f"messagePosition(messageId:{old.id},includeServiceMessages:true)", owner
        )
        == 3
    )
    pages = [await history(api, owner, chat, 1, i) for i in range(4)]
    assert all(page["count"] == 4 for page in pages)
    assert [page["items"][0]["id"] for page in pages] == [
        item["id"] for item in (await history(api, owner, chat))["items"]
    ]
    query = (
        f"messages(filters:{{chatId:{chat.id},pinnedOnly:true}})"
        "{count messages {id text}}"
    )
    assert [item["id"] for item in (await api.query(query, owner))["messages"]] == [
        old.id,
        new.id,
    ]
    await api.mutate(
        f'updateMessage(messageId:{old.id},input:{{text:"edited",mentionedUserIds:[]}}'
        ") {__typename}",
        owner,
    )
    assert (await api.query(query, owner))["messages"][0]["text"] == "edited"
    await api.mutate(f"deleteMessage(messageId:{old.id}) {{__typename}}", owner)
    assert (await api.query(query, owner))["count"] == 1
    assert (await history(api, owner, chat))["items"][0]["messageId"] is None
    await make.chats.delete(chat.id)
    assert await db.scalar(select(func.count()).select_from(ChatServiceMessage)) == 0


@pytest.mark.independent_connections
async def test_pin_delivered_to_peer_after_commit(api, make, redis):
    owner, peer, chat = (
        await make.user(),
        await make.user(),
        await make.chat(private=True),
    )
    for user in (owner, peer):
        await make.participant(chat, user)
    message = await make.message(chat, owner)
    await make.db.commit()
    subscription = """subscription { events(includeServiceMessages:true) {
      __typename ... on ChatServiceMessage {kind actor messageId}
    }}"""
    async with live_events(make.db, redis, peer, subscription) as socket:
        await pin(api, owner, message)
        event = (await receive(socket))["payload"]["data"]["events"]
        assert event == {
            "__typename": "ChatServiceMessage",
            "kind": "PIN",
            "messageId": message.id,
            "actor": f"{owner.name} {owner.surname}",
        }
        assert (await history(api, peer, chat))["items"][1]["pinnedAt"]
