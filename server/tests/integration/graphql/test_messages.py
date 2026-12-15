import pytest
from botocore.exceptions import ClientError

from server.config import settings
from server.services.attachments import AttachmentService
from server.services.notifications import NotificationService


async def test_reply_position_pagination_and_mentions_on_edit(api, make):
    chat = await make.chat()
    one, two, three = [await make.user() for _ in range(3)]
    for user in (one, two, three):
        await make.participant(chat, user)
    first = await api.send(one, chat.id, mentionedUserIds=[two.id])
    reply = await api.send(two, chat.id, text="Reply", replyToMessageId=first["id"])
    assert reply["replyTo"] == {"id": first["id"], "text": "Hello"}
    assert await api.query(f"messagePosition(messageId:{first['id']})", two) == 1
    page = await api.query(
        """messages(filters:{chatId:$id},pagination:{limit:1,offset:1}){
             __typename count messages {id user {id} chat {title}}
        }""",
        three,
        declare="($id:Int!)",
        variables={"id": chat.id},
        expect="MessagesMeta",
    )
    assert page["count"] == 2
    assert page["messages"] == [
        dict(id=first["id"], user={"id": one.id}, chat={"title": chat.title})
    ]
    await api.mutate(
        """updateMessage(messageId:$id,input:{text:"new",mentionedUserIds:[$user]}) {
           __typename ... on Message {text}
        }""",
        one,
        declare="($id:Int!,$user:Int!)",
        variables={"id": first["id"], "user": three.id},
        expect="Message",
    )
    assert (await make.messages.get(first["id"])).text == "new"
    (item,) = await NotificationService(make.db).get_list()
    assert item.user_id == three.id


async def test_rejects_empty_or_cross_chat_reply(api, make):
    chat, user = await make.chat(), await make.user()
    await make.participant(chat, user)
    other = await make.message(await make.chat(), user)
    await api.send(user, chat.id, text=" ", expect="InvalidInputError")
    for id in [-1, other.id]:
        await api.send(user, chat.id, replyToMessageId=id, expect="ObjectNotFoundError")
    assert await make.messages.count(chat_id=chat.id) == 0


@pytest.mark.parametrize(
    "case", ["owner", "chat", "count", "missing", "size", "thumbnail"]
)
async def test_reject_invalid_attachments_atomically(api, make, s3, case):
    user, chat = await make.user(), await make.chat()
    await make.participant(chat, user)
    valid = await make.attachment(chat, user)
    file = await make.attachment(
        await make.chat() if case == "chat" else chat,
        await make.user() if case == "owner" else user,
        "image/jpeg",
    )
    ids = [valid.id, file.id]
    if case == "count":
        ids = list(range(settings.ATTACHMENTS_MAX_PER_MESSAGE + 1))

    def head_object(*, Key, Bucket):
        if Key == file.key:
            if case == "missing":
                raise ClientError({"Error": {"Code": "404"}}, "HeadObject")
            if case == "size":
                return {"ContentLength": settings.ATTACHMENT_MAX_IMAGE_SIZE + 1}
        if Key == file.thumbnail_key and case == "thumbnail":
            return {"ContentLength": settings.ATTACHMENT_THUMBNAIL_MAX_SIZE + 1}
        return {"ContentLength": 12}

    s3.head_object.side_effect = head_object
    await api.send(
        user,
        chat.id,
        attachmentIds=ids,
        expect="ObjectNotFoundError"
        if case in ("owner", "chat")
        else "InvalidInputError",
    )
    assert await make.messages.count() == 0
    assert await AttachmentService(make.db).get_list(is_attached=False) == [valid, file]


@pytest.mark.parametrize("admin", [True, False])
async def test_missing_message_errors_depend_on_permissions(api, make, admin):
    user = await make.user(is_admin=admin)
    await api.query("messagePosition(messageId:-1)", user, error="read this message")
    for action, error in [
        (
            'updateMessage(messageId:-1,input:{text:"test",mentionedUserIds:[]})',
            "not the author",
        ),
        ("deleteMessage(messageId:-1)", "delete this message"),
    ]:
        await api.mutate(
            action + " {__typename}",
            user,
            expect="ObjectNotFoundError",
            error=None if admin else error,
        )
    assert await make.messages.count() == 0
