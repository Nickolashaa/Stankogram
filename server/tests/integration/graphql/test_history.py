import pytest
from sqlalchemy import func, select

from server.database.models.messages import ChatServiceMessage, Message
from server.database.models.notifications import Notification
from server.services.stats import StatsService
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
    stats = StatsService(db)
    before = await stats.get("UTC", 1)
    await pin(api, owner, new)
    await pin(api, owner, old)
    assert before == await stats.get("UTC", 1)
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


async def permissions(api, admin, chat, user, enabled):
    await api.mutate(
        "updateChatParticipantPermissions(input:$input) {__typename}",
        admin,
        declare="($input:ChatParticipantIn!)",
        variables={
            "input": dict(
                chatId=chat.id, userId=user.id, isAdmin=enabled, isMuted=enabled
            )
        },
        expect="ChatParticipant",
    )


async def test_chat_changes_members_and_account_deletion(api, make):
    owner, peer, admin = await make.user(), await make.user(), await make.admin()
    result = await api.mutate(
        'createPublicChat(input:{title:"Test",participantIds:[]}) { ... on Chat {id} }',
        owner,
    )
    chat = await make.chats.get(result["id"])
    await api.mutate(
        "addParticipantToChat(input:$link) {__typename}",
        owner,
        declare="($link:ChatParticipantIn!)",
        variables={
            "link": dict(chatId=chat.id, userId=peer.id, isAdmin=False, isMuted=False)
        },
        expect="ChatParticipant",
    )
    for enabled in (True, True, False):
        await permissions(api, owner, chat, peer, enabled)
    for _ in range(2):
        await api.mutate(
            f'updateChat(chatId:{chat.id}, input:{{title:"New"}}) {{__typename}}',
            admin,
            expect="Chat",
        )
    await api.mutate(
        f"leaveChat(chatId:{chat.id}) {{__typename}}", owner, expect="Chat"
    )
    await make.participant(chat, owner)
    for _ in range(2):
        await api.mutate(
            f"removeParticipantFromChat(chatId:{chat.id},userId:{owner.id})", peer
        )
    await make.participant(chat, owner)
    await api.mutate(f"userDelete(id:{peer.id})", admin)
    events = (await history(api, owner, chat))["items"][::-1]
    assert [row["kind"] for row in events] == [
        "CHAT_CREATED",
        "MEMBER_ADDED",
        "ADMIN_GRANTED",
        "MUTED",
        "ADMIN_REVOKED",
        "UNMUTED",
        "CHAT_RENAMED",
        "MEMBER_LEFT",
        "ADMIN_TRANSFERRED",
        "MEMBER_REMOVED",
        "ACCOUNT_DELETED",
        "ADMIN_TRANSFERRED",
    ]
    assert events[6]["actor"] == "Администратор"
    assert events[6]["previousTitle"] == "Test"
    assert events[-2]["target"] == f"{peer.name} {peer.surname}"


async def test_university_and_roll_call_links(api, make):
    admin, group = await make.admin(), await make.group()
    chat = await make.chat(group=group)
    head, peer = await make.user(group=group), await make.user()
    await make.participant(chat, head)
    for new_id in (group.id, group.id, "null"):
        await api.mutate(
            f"studentGroupUpdate(userId:{peer.id},groupId:{new_id}) {{__typename}}",
            admin,
            expect="User",
        )
    for enabled in (True, False):
        await permissions(api, admin, chat, head, enabled)
    await api.mutate(
        f'updateUniversityGroup(id:{group.id},title:"New") {{__typename}}',
        admin,
        expect="UniversityGroup",
    )
    message = await make.message(chat, head)
    roll = await make.roll_call(message)
    for field in ("markRollCall", "unmarkRollCall"):
        await api.mutate(
            f"{field}(rollCallId:{roll.id}) {{__typename}}", head, expect="RollCall"
        )
    await make.messages.delete(message.id)
    events = (await history(api, head, chat))["items"][::-1]
    assert [row["kind"] for row in events] == [
        "STUDENT_ADDED",
        "STUDENT_REMOVED",
        "HEAD_GRANTED",
        "MUTED",
        "HEAD_REVOKED",
        "UNMUTED",
        "GROUP_RENAMED",
        "ROLL_CALL_MARKED",
        "ROLL_CALL_UNMARKED",
    ]
    assert events[-1]["rollCallId"] == roll.id and events[-1]["messageId"] is None


async def test_history_failure_rolls_back_changes(api, make, monkeypatch):
    from server.services.messages.history import HistoryRecorder
    from tests.helpers.xlsx import spreadsheet

    async def fail(*args, **kwargs):
        raise RuntimeError("history unavailable")

    monkeypatch.setattr(HistoryRecorder, "record", fail)
    admin, group = await make.admin(), await make.group()
    chat = await make.chat(group=group)
    owner = await make.user(group=group)
    await make.participant(chat, owner, admin=True)
    message = await make.message(chat, owner)
    await api.mutate(
        f"pinMessage(messageId:{message.id}) {{id}}", owner, error="history unavailable"
    )
    assert (await make.messages.get(message.id)).pinned_at is None
    content = spreadsheet(
        ("Smith", "Ann", None, "ann@example.com", "STUDENT", group.title)
    )
    await api.mutate(
        "usersImport(file:$file) {__typename}",
        admin,
        upload=("users.xlsx", content),
        error="history unavailable",
    )
    assert await make.participants.count(chat_id=chat.id) == 1
    assert (await api.query("users {count}", admin))["count"] == 2
