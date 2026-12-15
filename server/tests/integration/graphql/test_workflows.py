import re
from datetime import UTC, datetime, timedelta
from unittest.mock import Mock
from uuid import UUID

import pytest
from sqlalchemy import select

from server.database.models.auth import CancelledToken
from server.services.attachments import AttachmentService
from server.services.auth.schemas import JWTPayload
from server.services.notifications import NotificationService
from server.services.queues import QueueService
from server.services.roll_calls import RollCallService
from tests.factories import PASSWORD
from tests.helpers.graphql import user_input


async def test_provision_login_profile_rotate_logout(api, make):
    admin = await make.admin()
    email = "new@example.com"
    created = await api.mutate(
        """userCreate(input:$input) { __typename ... on CreatedUser {
            password user {id email}
        }}""",
        admin,
        declare="($input:UserIn!)",
        variables={"input": user_input(email)},
        expect="CreatedUser",
    )
    assert created["user"]["email"] == email
    pair = await api.login(email, created["password"])
    (cookie,) = api.client.cookies.jar
    assert cookie.name == "refresh_token" and cookie.value == pair["refreshToken"]
    assert cookie.secure and cookie.path == "/api"
    assert cookie.has_nonstandard_attr("HttpOnly")
    me = await api.query(
        "me {__typename ... on User {id email fullName}}",
        pair["accessToken"],
        expect="User",
    )
    assert me["id"] == created["user"]["id"] and me["fullName"] == "Smith Jane"
    renewed = await api.mutate(
        "refresh {__typename ... on JWTs {accessToken refreshToken}}", expect="JWTs"
    )
    assert renewed["accessToken"] != pair["accessToken"]
    assert (
        api.client.cookies["refresh_token"] == renewed["refreshToken"] != cookie.value
    )
    await api.query("me {__typename}", renewed["accessToken"], expect="User")
    assert await api.mutate("logout") is None
    assert "refresh_token" not in api.client.cookies
    cancelled = await make.db.scalars(select(CancelledToken.jti))
    assert set(cancelled) == {
        UUID(JWTPayload.from_token(tokens["refreshToken"]).jti)
        for tokens in [pair, renewed]
    }


async def test_reset_password_from_emails_and_login(api, make, redis, smtp):
    user = await make.user()
    request = f'userResetPasswordRequest(email:"{user.email}") {{__typename}}'
    assert await api.mutate(request) is None
    await api.mutate(request, expect="TooManyRequestsError")
    smtp.assert_awaited_once()

    def body():
        message = smtp.await_args.args[0]
        assert message["To"] == user.email
        return message.get_payload(0).get_payload(decode=True).decode()

    match = re.search(rf"id={user.id}&code=(\d+)", body())
    assert match
    code = match.group(1)
    confirm = f'userResetPasswordConfirm(id:{user.id},code:"{code}") {{__typename}}'
    assert await api.mutate(confirm) is None
    assert not await redis.exists(f"password_reset:{user.id}")
    assert smtp.await_count == 2
    match = re.search(r"monospace;\">([A-Za-z0-9]+)</div>", body())
    assert match
    await api.mutate(confirm, expect="ObjectNotFoundError")
    await api.login(user.email, PASSWORD, "ObjectNotFoundError")
    await api.login(user.email, match.group(1))


async def test_public_chat_mentions_read_and_hide(api, make):
    owner, peer, outsider = [await make.user() for _ in range(3)]
    chat = await api.mutate(
        """createPublicChat(input:{title:"Class",participantIds:[$peer]}) {
          __typename ... on Chat {id participants {isAdmin user {id}}}
        }""",
        owner,
        declare="($peer:Int!)",
        variables={"peer": peer.id},
        expect="Chat",
    )
    assert {p["user"]["id"]: p["isAdmin"] for p in chat["participants"]} == {
        owner.id: True,
        peer.id: False,
    }
    message = await api.send(
        owner,
        chat["id"],
        text="Hi!",
        mentionedUserIds=[owner.id, peer.id, peer.id, outsider.id],
    )
    assert await NotificationService(make.db).count() == 1
    inbox = """meNotifications(pagination:{limit:5,offset:0}) {
        __typename count notifications {id isHidden message {id text user {id}}}
    }"""
    result = await api.query(inbox, peer, expect="NotificationsMeta")
    (item,) = result["notifications"]
    assert result["count"] == 1 and not item["isHidden"]
    assert item["message"] == dict(id=message["id"], text="Hi!", user={"id": owner.id})
    mine = await api.query(
        """meChats(filters:{type:PUBLIC,searchQuery:"class"}) {
            __typename ... on ChatsMeta {count chats {id lastMessage {id text}}}
        }""",
        peer,
        expect="ChatsMeta",
    )
    assert mine["count"] == 1
    assert mine["chats"] == [
        dict(id=chat["id"], lastMessage=dict(id=message["id"], text="Hi!"))
    ]
    read = await api.mutate(
        "markChatRead(chatId:$id) {__typename ... on ChatParticipant {lastReadAt}}",
        peer,
        declare="($id:Int!)",
        variables={"id": chat["id"]},
        expect="ChatParticipant",
    )
    stored = await make.participants.get_or_none(chat["id"], peer.id)
    assert stored.last_read_at == datetime.fromisoformat(read["lastReadAt"])
    hide = f"hideNotification(id:{item['id']}) {{__typename}}"
    await api.mutate(hide, owner, expect="ObjectNotFoundError")
    assert (await api.query(inbox, peer))["count"] == 1
    assert await api.mutate(hide, peer) is None
    assert (await api.query(inbox, peer))["count"] == 0


@pytest.mark.parametrize("mime,kind", [("image/png", "IMAGE"), ("text/plain", "FILE")])
async def test_prepare_send_read_and_delete_file(api, make, s3, mime, kind):
    sender, reader = await make.user(), await make.user()
    chat = await make.chat()
    for actor in (sender, reader):
        await make.participant(chat, actor)
    result = await api.mutate(
        """createAttachmentUpload(input:$input) {
          __typename ... on AttachmentUpload {
            uploadUrl thumbnailUploadUrl attachment {id name size kind}
          }
        }""",
        sender,
        declare="($input:AttachmentUploadIn!)",
        variables={
            "input": dict(chatId=chat.id, name="file", contentType=mime, size=10)
        },
        expect="AttachmentUpload",
    )
    (item,) = await AttachmentService(make.db).get_list(is_attached=False)
    assert result["attachment"] == dict(id=item.id, name="file", size=10, kind=kind)
    assert result["uploadUrl"].endswith("put_object/" + item.key)
    if item.thumbnail_key:
        assert result["thumbnailUploadUrl"].endswith(item.thumbnail_key)
    else:
        assert result["thumbnailUploadUrl"] is None
    s3.head_object.return_value = {"ContentLength": 12}
    sent = await api.send(sender, chat.id, text="", attachmentIds=[item.id, item.id])
    assert sent["attachments"] == [dict(id=item.id, size=12, name="file")]
    await api.send(
        sender, chat.id, attachmentIds=[item.id], expect="ObjectNotFoundError"
    )
    page = await api.query(
        """messages(filters:{chatId:$id}) {count messages {
            id attachments {id url downloadUrl thumbnailUrl}
        }}""",
        reader,
        declare="($id:Int!)",
        variables={"id": chat.id},
    )
    assert page["count"] == 1 and page["messages"][0]["id"] == sent["id"]
    (file,) = page["messages"][0]["attachments"]
    assert file["url"].endswith(item.key) and file["downloadUrl"].endswith(item.key)
    assert bool(file["thumbnailUrl"]) == bool(item.thumbnail_key)
    await api.mutate(
        f"deleteMessage(messageId:{sent['id']}) {{__typename}}",
        sender,
        expect="Message",
    )
    assert await make.messages.count() == 0
    assert await AttachmentService(make.db).get_list() == []
    assert [c.kwargs["Key"] for c in s3.delete_object.await_args_list] == [
        key for key in (item.key, item.thumbnail_key) if key
    ]


async def test_group_transfer_moves_membership_and_removes_queue_entry(api, make):
    admin = await make.admin()

    async def create(title):
        return await api.mutate(
            """createUniversityChat(input:{title:$title,universityGroupTitle:$title}){
                __typename ... on Chat {id universityGroup {id}}
            }""",
            admin,
            declare="($title:String!)",
            variables={"title": title},
            expect="Chat",
        )

    old, new = await create("First"), await create("Second")
    email = "student@example.com"
    old_id, new_id = old["universityGroup"]["id"], new["universityGroup"]["id"]
    created = await api.mutate(
        "userCreate(input:$user) {__typename ... on CreatedUser {password user {id}}}",
        admin,
        declare="($user:UserIn!)",
        variables={"user": user_input(email, old_id)},
        expect="CreatedUser",
    )
    student_id = created["user"]["id"]
    token = (await api.login(email, created["password"]))["accessToken"]
    assert await make.participants.get_or_none(old["id"], student_id)
    queue = await api.mutate(
        'createQueue(universityGroupId:$id,title:"Lab") {__typename ... on Queue {id}}',
        admin,
        declare="($id:Int!)",
        variables={"id": old_id},
        expect="Queue",
    )
    await api.mutate(
        f"joinQueue(queueId:{queue['id']}) {{__typename}}", token, expect="Queue"
    )
    moved = await api.mutate(
        """userUpdate(id:$id,input:$user) {
          __typename ... on User {universityGroup {id}}
        }""",
        admin,
        declare="($id:Int!,$user:UserIn!)",
        variables={"id": student_id, "user": user_input(email, new_id)},
        expect="User",
    )
    assert moved["universityGroup"]["id"] == new_id
    assert await make.participants.get_or_none(old["id"], student_id) is None
    assert await make.participants.get_or_none(new["id"], student_id)
    assert (await QueueService(make.db).get(queue["id"])).members == []
    await api.query(
        f"queues(universityGroupId:{old_id}) {{id}}",
        token,
        error="not university group member",
    )


async def test_roll_call_mark_unmark_and_close(api, make, monkeypatch):
    chat = await make.chat()
    owner, member = await make.user(), await make.user()
    await make.participant(chat, owner, admin=True)
    await make.participant(chat, member)
    clock = Mock()
    clock.now.return_value = datetime(2026, 1, 1, tzinfo=UTC)
    monkeypatch.setattr("server.services.roll_calls.service.datetime", clock)
    deadline = clock.now.return_value + timedelta(hours=1)
    sent = await api.send(
        owner, chat.id, text="Here?", rollCallDeadline=deadline.isoformat()
    )
    id = sent["rollCall"]["id"]
    assert sent["rollCall"]["marks"] == []

    async def action(field, expect="RollCall"):
        return await api.mutate(
            field + "(rollCallId:$id) {__typename ... on RollCall {marks {user {id}}}}",
            member,
            declare="($id:Int!)",
            variables={"id": id},
            expect=expect,
        )

    assert (await action("markRollCall"))["marks"] == [{"user": {"id": member.id}}]
    await action("markRollCall", "ObjectAlreadyExistsError")
    assert (await action("unmarkRollCall"))["marks"] == []
    await action("unmarkRollCall", "ObjectNotFoundError")
    clock.now.return_value = deadline
    await action("markRollCall", "InvalidInputError")
    await action("unmarkRollCall", "InvalidInputError")
    assert (await RollCallService(make.db).get(id)).marks == []
