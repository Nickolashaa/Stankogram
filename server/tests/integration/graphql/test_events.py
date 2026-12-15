import asyncio
from contextlib import asynccontextmanager

import pytest

from server.services.auth import AuthService
from server.services.presence import PresenceService
from tests.helpers.graphql import access_token
from tests.helpers.redis import wait_for_listener
from tests.helpers.websocket import receive, subscribe

pytestmark = pytest.mark.independent_connections

SUBSCRIPTION = """subscription {
    events {
      __typename
      ... on CreateMessage {message {id text user {id}}}
      ... on UpdateMessage {message {id text}}
      ... on DeleteMessage {message {id}}
    }
}"""


@asynccontextmanager
async def live_events(db, redis, listener, subscription):
    presence = PresenceService(redis)
    async with subscribe(access_token(listener), subscription) as socket:
        await wait_for_listener(redis, listener.id)
        yield socket
    # GraphQL cancels the subscription iterator in a separate task. Wait for
    # its final database commit, which follows removal of the Redis connection.
    async with asyncio.timeout(5):
        while (await AuthService(db).get(listener.id)).last_online_at is None:
            await asyncio.sleep(0.01)
    assert await presence.are_online([listener.id]) == [False]


@pytest.mark.parametrize("reason", ["missing", "invalid", "blocked"])
async def test_invalid_subscription_never_marks_user_online(make, redis, reason):
    user = await make.user(is_blocked=reason == "blocked")
    await make.db.commit()
    token = {"missing": None, "invalid": "bad", "blocked": access_token(user)}[reason]
    async with subscribe(token, SUBSCRIPTION) as socket:
        frame = await receive(socket)
        assert frame["id"] == "1"
        assert frame["payload"]["errors"][0]["message"] == "User is not authenticated"
    assert await PresenceService(redis).are_online([user.id]) == [False]
    assert (await AuthService(make.db).get(user.id)).last_online_at is None


async def test_subscription_delivers_events_and_disconnect_updates_presence(
    api, make, redis
):
    listener, author = await make.user(), await make.user()
    chat = await make.chat()
    for actor in (listener, author):
        await make.participant(chat, actor)
    await make.db.commit()
    presence = PresenceService(redis)
    assert await presence.are_online([listener.id]) == [False]
    async with live_events(make.db, redis, listener, SUBSCRIPTION) as socket:
        assert await presence.are_online([listener.id, author.id]) == [True, False]
        sent = await api.send(author, chat.id, text="live")
        frame = await receive(socket)
        assert frame["type"] == "next" and frame["id"] == "1"
        event = frame["payload"]["data"]["events"]
        assert event == {
            "__typename": "CreateMessage",
            "message": {"id": sent["id"], "text": "live", "user": {"id": author.id}},
        }
        await api.mutate(
            'updateMessage(messageId:$id,input:{text:"edit",mentionedUserIds:[]})'
            " {__typename}",
            author,
            declare="($id:Int!)",
            variables={"id": sent["id"]},
            expect="Message",
        )
        event = (await receive(socket))["payload"]["data"]["events"]
        assert event["__typename"] == "UpdateMessage"
        assert event["message"]["text"] == "edit"
        await api.mutate(
            f"deleteMessage(messageId:{sent['id']}) {{__typename}}",
            author,
            expect="Message",
        )
        event = (await receive(socket))["payload"]["data"]["events"]
        assert event == {"__typename": "DeleteMessage", "message": {"id": sent["id"]}}


async def test_member_receives_queue_changes_for_own_group_only(api, make, redis):
    admin = await make.admin()
    own, other = await make.group(), await make.group()
    listener = await make.user(group=own)
    await make.db.commit()
    subscription = """subscription {events {
        __typename
        ... on CreateQueue {queue {id title}}
        ... on UpdateQueue {queue {id title}}
        ... on DeleteQueue {queue {id title}}
    }}"""
    async with live_events(make.db, redis, listener, subscription) as socket:
        for group in [other, own]:
            created = await api.mutate(
                """createQueue(universityGroupId:$id,title:"Lab") {
                   __typename ... on Queue {id}
                }""",
                admin,
                declare="($id:Int!)",
                variables={"id": group.id},
                expect="Queue",
            )
        queue_id = created["id"]
        for mutation, event, title in [
            (None, "CreateQueue", "Lab"),
            (f'updateQueue(queueId:{queue_id},title:"New")', "UpdateQueue", "New"),
            (f"deleteQueue(queueId:{queue_id})", "DeleteQueue", "New"),
        ]:
            if mutation:
                await api.mutate(mutation + " {__typename}", admin, expect="Queue")
            result = (await receive(socket))["payload"]["data"]["events"]
            assert result == {
                "__typename": event,
                "queue": {"id": queue_id, "title": title},
            }


async def test_membership_and_roll_call_events(api, make, redis):
    listener, owner = await make.user(), await make.user()
    chat = await make.chat()
    await make.participant(chat, owner, admin=True)
    roll_call = await make.roll_call(await make.message(chat, owner))
    await make.db.commit()
    subscription = """subscription {events {
        __typename
        ... on AddChatParticipant {chatId participant {user {id}}}
        ... on UpdateRollCall {rollCall {id marks {user {id}}}}
        ... on RemoveChatParticipant {chatId participant {user {id}}}
    }}"""
    async with live_events(make.db, redis, listener, subscription) as socket:
        await api.mutate(
            "addParticipantToChat(input:$link) {__typename}",
            owner,
            declare="($link:ChatParticipantIn!)",
            variables={
                "link": dict(
                    userId=listener.id, chatId=chat.id, isAdmin=False, isMuted=False
                )
            },
            expect="ChatParticipant",
        )
        participant = {"chatId": chat.id, "participant": {"user": {"id": listener.id}}}
        added = (await receive(socket))["payload"]["data"]["events"]
        assert added == {"__typename": "AddChatParticipant", **participant}
        await api.mutate(
            f"markRollCall(rollCallId:{roll_call.id}) {{__typename}}",
            owner,
            expect="RollCall",
        )
        marked = (await receive(socket))["payload"]["data"]["events"]
        assert marked == {
            "__typename": "UpdateRollCall",
            "rollCall": {"id": roll_call.id, "marks": [{"user": {"id": owner.id}}]},
        }
        await api.mutate(
            f"removeParticipantFromChat(chatId:{chat.id},userId:{listener.id})", owner
        )
        removed = (await receive(socket))["payload"]["data"]["events"]
        assert removed == {"__typename": "RemoveChatParticipant", **participant}
