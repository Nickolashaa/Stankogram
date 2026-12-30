import pytest

from server.services.attachments import AttachmentService


async def test_private_chat_peer_duplicate_and_restrictions(api, make):
    user, peer = await make.user(), await make.user()
    operation = """createPrivateChat(input:{participantId:$id}) {
        __typename ... on Chat {id title avatarUrl type participants {user {id}}}
    }"""

    async def create(id, expect):
        return await api.mutate(
            operation, user, declare="($id:Int!)", variables={"id": id}, expect=expect
        )

    await create(-1, "ObjectNotFoundError")
    assert await make.chats.count() == 0
    chat = await create(peer.id, "Chat")
    assert chat["type"] == "PRIVATE" and chat["title"] == peer.full_name
    assert chat["avatarUrl"].endswith(f"avatars/{peer.id}.jpg")
    assert {p["user"]["id"] for p in chat["participants"]} == {user.id, peer.id}
    await create(peer.id, "ObjectAlreadyExistsError")
    admin = await make.admin()
    for field, actor in [
        ("leaveChat(chatId:$id)", user),
        ("deleteChat(chatId:$id)", admin),
        ('updateChat(chatId:$id,input:{title:"bad"})', admin),
        ("chatAvatarDelete(chatId:$id)", admin),
    ]:
        await api.mutate(
            field + " {__typename}",
            actor,
            declare="($id:Int!)",
            variables={"id": chat["id"]},
            expect="InvalidInputError",
        )
    assert await make.chats.count() == 1


@pytest.mark.parametrize("duplicate", [True, False])
async def test_public_chat_rolls_back_partial_participants(api, make, duplicate):
    user, peer = await make.user(), await make.user()
    await api.mutate(
        'createPublicChat(input:{title:"Lab",participantIds:$ids}) {__typename}',
        user,
        declare="($ids:[Int!]!)",
        variables={"ids": [peer.id, peer.id if duplicate else -1]},
        expect="ObjectAlreadyExistsError" if duplicate else "ObjectNotFoundError",
    )
    assert await make.chats.count() == await make.participants.count() == 0


async def test_manage_public_chat_and_leave(api, make, s3):
    user, peer = await make.user(), await make.user()
    chat = await make.chat()
    await make.participant(chat, user, admin=True)
    data = dict(chatId=chat.id, userId=peer.id, isAdmin=False, isMuted=False)

    async def participant(action, expect):
        return await api.mutate(
            action
            + "(input:$input) {__typename ... on ChatParticipant {isAdmin isMuted}}",
            user,
            declare="($input:ChatParticipantIn!)",
            variables={"input": data},
            expect=expect,
        )

    await participant("updateChatParticipantPermissions", "ObjectNotFoundError")
    await participant("addParticipantToChat", "ChatParticipant")
    await participant("addParticipantToChat", "ObjectAlreadyExistsError")
    data.update(isMuted=True)
    result = await participant("updateChatParticipantPermissions", "ChatParticipant")
    assert result["isMuted"] and not result["isAdmin"]
    assert (await make.participants.get_or_none(chat.id, peer.id)).is_muted
    await api.mutate(
        f"removeParticipantFromChat(chatId:{chat.id},userId:{peer.id})", user
    )
    assert await make.participants.get_or_none(chat.id, peer.id) is None
    item = await make.attachment(chat, user)
    await api.mutate(f"leaveChat(chatId:{chat.id}) {{__typename}}", user, expect="Chat")
    assert await make.chats.count() == 0
    assert {c.kwargs["Key"] for c in s3.delete_object.await_args_list} == {
        item.key,
        f"chats/{chat.id}/avatar.jpg",
    }


async def test_admin_lists_and_deletes_chats(api, make):
    admin = await make.admin()
    for title in ["Lab", "Other", "LAB 2"]:
        await make.chat(title=title)
    result = await api.query(
        """chats(filters:{types:[PUBLIC],searchQuery:"lab"},
          pagination:{limit:1,offset:1}) {
            __typename count chats {id type title participants {id}}
        }""",
        admin,
        expect="ChatsMeta",
    )
    assert result["count"] == 2
    (chat,) = result["chats"]
    assert chat["type"] == "PUBLIC" and "lab" in chat["title"].lower()
    operation = f"deleteChat(chatId:{chat['id']}) {{__typename}}"
    await api.mutate(operation, admin, expect="Chat")
    await api.mutate(operation, admin, expect="ObjectNotFoundError")
    assert await make.chats.count() == 2


@pytest.mark.parametrize("target", ["user", "chat"])
async def test_avatar_upload_replace_delete(api, make, s3, target):
    user = await make.user()
    if target == "user":
        field = "userAvatarUpdate(file:$file)"
        delete = "userAvatarDelete"
        typename = "User"
        key = f"avatars/{user.id}.jpg"
    else:
        chat = await make.chat()
        await make.participant(chat, user, admin=True)
        field = f"chatAvatarUpdate(chatId:{chat.id},file:$file)"
        delete = f"chatAvatarDelete(chatId:{chat.id})"
        typename = "Chat"
        key = f"chats/{chat.id}/avatar.jpg"
    operation = field + " {__typename ... on " + typename + " {avatarUrl}}"
    await api.mutate(
        operation, user, upload=("bad.jpg", b"png"), expect="InvalidInputError"
    )
    s3.put_object.assert_not_awaited()
    for body in [b"\xff\xd8\xff1", b"\xff\xd8\xff2"]:
        result = await api.mutate(
            operation, user, upload=("a.jpg", body, "image/jpeg"), expect=typename
        )
        assert result["avatarUrl"].endswith(key)
        params = s3.put_object.await_args.kwargs
        assert (params["Key"], params["Body"], params["ContentType"]) == (
            key,
            body,
            "image/jpeg",
        )
    await api.mutate(delete + " {__typename}", user, expect=typename)
    s3.delete_object.assert_awaited_once()
    assert s3.delete_object.await_args.kwargs["Key"] == key
    if target == "chat":
        history = await api.query(
            f"chatHistory(chatId:{chat.id})"
            "{items {... on ChatServiceMessage {kind}}}",
            user,
        )
        assert [row["kind"] for row in history["items"]] == [
            "AVATAR_DELETED",
            "AVATAR_CHANGED",
            "AVATAR_CHANGED",
        ]


async def test_invalid_upload_does_not_create_attachment(api, make):
    chat, user = await make.chat(), await make.user()
    await make.participant(chat, user)
    await api.mutate(
        """createAttachmentUpload(input:{
            chatId:$id,name:"x",contentType:"invalid",size:1
        }) {__typename}""",
        user,
        declare="($id:Int!)",
        variables={"id": chat.id},
        expect="InvalidInputError",
    )
    assert await AttachmentService(make.db).get_list() == []


async def test_public_chat_creator_leaves_without_deleting_shared_chat(api, make, s3):
    owner, peer = await make.user(), await make.user()
    chat = await api.mutate(
        'createPublicChat(input:{title:"Class",participantIds:null})'
        " {__typename ... on Chat {id}}",
        owner,
        expect="Chat",
    )
    id = chat["id"]
    await api.mutate(
        """addParticipantToChat(input:{chatId:$id,userId:$peer,isAdmin:false,
            isMuted:false}) {__typename}""",
        owner,
        declare="($id:Int!,$peer:Int!)",
        variables={"id": id, "peer": peer.id},
        expect="ChatParticipant",
    )
    await api.mutate(
        f"deleteChat(chatId:{id}) {{__typename}}", owner, error="not admin"
    )
    await api.mutate(f"leaveChat(chatId:{id}) {{__typename}}", owner, expect="Chat")
    assert (await make.participants.get_or_none(id, peer.id)).is_admin
    assert await make.participants.get_or_none(id, owner.id) is None
    s3.delete_object.assert_not_awaited()


async def test_missing_chat_and_participant_errors(api, make):
    admin = await make.admin()
    for field in [
        'updateChat(chatId:-1,input:{title:"X"})',
        "chatAvatarDelete(chatId:-1)",
    ]:
        await api.mutate(field + " {__typename}", admin, expect="ObjectNotFoundError")
    await api.mutate(
        "chatAvatarUpdate(chatId:-1,file:$file) {__typename}",
        admin,
        upload=("a.jpg", b"\xff\xd8\xff"),
        expect="ObjectNotFoundError",
    )
    chat = await make.chat()
    await api.mutate(
        """addParticipantToChat(input:{chatId:$id,userId:-1,isAdmin:false,
        isMuted:false}) {__typename}""",
        admin,
        declare="($id:Int!)",
        variables={"id": chat.id},
        expect="ObjectNotFoundError",
    )
    assert await make.participants.count() == 0
