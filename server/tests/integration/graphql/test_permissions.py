import pytest

from server.services.attachments import AttachmentService
from server.services.auth import AuthService
from server.services.roll_calls import RollCallService


@pytest.mark.parametrize("role", ["anonymous", "user", "blocked", "admin"])
async def test_admin_permissions(api, make, role):
    target = await make.user()
    actor = (
        None
        if role == "anonymous"
        else await make.user(
            is_admin=role in ("admin", "blocked"), is_blocked=role == "blocked"
        )
    )
    error = {
        "anonymous": "not authenticated",
        "user": "not admin",
        "blocked": "not authenticated",
        "admin": None,
    }[role]
    await api.mutate(
        f"userBlock(id:{target.id}) {{__typename}}", actor, expect="User", error=error
    )
    assert (await AuthService(make.db).get(target.id)).is_blocked is (role == "admin")
    if error:
        for query in (
            "adminStats {__typename}",
            "usersImportTemplate {filename}",
            "universityGroups {title}",
        ):
            await api.query(query, actor, error=error)
        await api.query("chats {count}", actor, error="not admin")
        await api.mutate(f"userDelete(id:{target.id})", actor, error=error)
        assert await AuthService(make.db).get(target.id) == target


@pytest.mark.parametrize(
    "role,can_edit,can_send,can_read",
    [
        ("global", True, False, False),
        ("chat_admin", True, True, True),
        ("member", False, True, True),
        ("muted", False, False, True),
        ("outsider", False, False, False),
    ],
)
async def test_chat_roles(api, make, role, can_edit, can_send, can_read):
    chat = await make.chat()
    user = await make.user(is_admin=role == "global")
    if role not in ("global", "outsider"):
        await make.participant(
            chat, user, admin=role == "chat_admin", muted=role == "muted"
        )
    await api.mutate(
        'updateChat(chatId:$id,input:{title:"New"}) {__typename ... on Chat {title}}',
        user,
        declare="($id:Int!)",
        variables={"id": chat.id},
        expect="Chat",
        error=None if can_edit else "not chat admin",
    )
    assert (await make.chats.get(chat.id)).title == ("New" if can_edit else chat.title)
    denied = None if can_send else "create message"
    await api.send(user, chat.id, error=denied)
    assert await make.messages.count() == int(can_send)
    await api.mutate(
        """createAttachmentUpload(input:{
            chatId:$id, name:"file", size:12, contentType:"text/plain"
        }) {__typename}""",
        user,
        declare="($id:Int!)",
        variables={"id": chat.id},
        expect="AttachmentUpload",
        error=denied,
    )
    assert len(await AttachmentService(make.db).get_list()) == int(can_send)
    await api.query(
        f"messages(filters:{{chatId:{chat.id}}}) {{__typename count}}",
        user,
        expect="MessagesMeta",
        error=None if can_read else "not chat participant",
    )
    if not can_read:
        await api.mutate(
            f"markChatRead(chatId:{chat.id}) {{__typename}}",
            user,
            error="not chat participant",
        )


@pytest.mark.parametrize(
    "role,edit,delete",
    [
        ("global", True, True),
        ("author", True, True),
        ("chat_admin", False, True),
        ("member", False, False),
        ("outsider", False, False),
    ],
)
async def test_message_ownership(api, make, role, edit, delete):
    chat = await make.chat()
    user = await make.user(is_admin=role == "global")
    if role not in ("global", "outsider"):
        await make.participant(chat, user, admin=role == "chat_admin")
    author = user if role == "author" else await make.user()
    message = await make.message(chat, author)
    if role == "outsider":
        await api.query(
            f"messagePosition(messageId:{message.id})", user, error="read this message"
        )
    await api.mutate(
        """updateMessage(messageId:$id,input:{text:"new",mentionedUserIds:[]})
           {__typename}""",
        user,
        declare="($id:Int!)",
        variables={"id": message.id},
        expect="Message",
        error=None if edit else "not the author",
    )
    assert (await make.messages.get(message.id)).text == (
        "new" if edit else message.text
    )
    await api.mutate(
        f"deleteMessage(messageId:{message.id}) {{__typename}}",
        user,
        expect="Message",
        error=None if delete else "delete this message",
    )
    assert (await make.messages.get_or_none(message.id) is None) is delete


@pytest.mark.parametrize("university", [True, False])
async def test_participant_management_denials(api, make, university):
    group = await make.group() if university else None
    chat = await make.chat(group=group)
    actor, target = await make.user(group=group), await make.user(group=group)
    await make.participant(chat, actor, admin=university)
    before = await make.participant(chat, target)
    args = dict(chatId=chat.id, userId=target.id, isAdmin=True, isMuted=True)
    error = "cannot be changed" if university else "cannot manage"
    await api.mutate(
        f"removeParticipantFromChat(chatId:{chat.id},userId:{target.id})",
        actor,
        error=error,
    )
    for action in ["addParticipantToChat", "updateChatParticipantPermissions"]:
        await api.mutate(
            action + "(input:$input) {__typename}",
            actor,
            declare="($input:ChatParticipantIn!)",
            variables={"input": args},
            error=error if action == "addParticipantToChat" else "cannot manage",
        )
    assert await make.participants.get_or_none(chat.id, target.id) == before


@pytest.mark.parametrize("action", ["markRollCall", "unmarkRollCall"])
async def test_roll_call_excludes_outsiders(api, make, action):
    call = await make.roll_call(
        await make.message(await make.chat(), await make.user())
    )
    outsider = await make.user()
    for id in (call.id, -1):
        await api.mutate(
            f"{action}(rollCallId:{id}) {{__typename}}",
            outsider,
            error="not roll call chat participant",
        )
    assert await RollCallService(make.db).get(call.id) == call


@pytest.mark.parametrize(
    "field",
    [
        "users {count}",
        "meChats {__typename}",
        "meNotifications {count}",
        "messages(filters:{chatId:1}) {count}",
        "messagePosition(messageId:1)",
        "queues(universityGroupId:1) {id}",
    ],
)
async def test_anonymous_queries_are_denied(api, field):
    await api.query(field, error="not authenticated")


@pytest.mark.parametrize(
    "field",
    [
        "userAvatarDelete {id}",
        "hideNotification(id:1) {__typename}",
        "createPrivateChat(input:{participantId:1}) {__typename}",
        'createPublicChat(input:{title:"Bad",participantIds:[]}) {__typename}',
        "leaveChat(chatId:1) {__typename}",
        "joinQueue(queueId:1) {__typename}",
        "leaveQueue(queueId:1) {__typename}",
    ],
)
async def test_anonymous_mutations_are_denied(api, field, make, s3):
    await api.mutate(field, error="not authenticated")
    assert await make.chats.count() == 0
    s3.delete_object.assert_not_awaited()


@pytest.mark.parametrize(
    "name", ["userAvatarUpdate", "chatAvatarUpdate", "usersImport"]
)
async def test_upload_requires_authorization(api, make, s3, name):
    actor = None if name == "userAvatarUpdate" else await make.user()
    args = "chatId:1,file:$file" if name == "chatAvatarUpdate" else "file:$file"
    errors = {
        "userAvatarUpdate": "not authenticated",
        "chatAvatarUpdate": "not chat admin",
        "usersImport": "not admin",
    }
    await api.mutate(
        f"{name}({args}) {{__typename}}",
        actor,
        upload=("file.jpg", b"\xff\xd8\xff"),
        error=errors[name],
    )
    s3.put_object.assert_not_awaited()


async def test_regular_user_cannot_manage_accounts_or_university_groups(api, make):
    actor, target = await make.user(), await make.user()
    data = """{name:"A",surname:"B",patronymic:null,email:"new@example.com",
          role:STUDENT,isAdmin:true,universityGroupId:null}"""
    for field in [
        f"userCreate(input:{data})",
        f"userUpdate(id:{actor.id},input:{data})",
        f"studentGroupUpdate(userId:{target.id},groupId:null)",
        f"userResetPassword(id:{target.id})",
        f"userUnblock(id:{target.id})",
        'createUniversityChat(input:{title:"Class",universityGroupTitle:"Group"})',
        'updateUniversityGroup(id:1,title:"New")',
    ]:
        await api.mutate(field + " {__typename}", actor, error="not admin")
    assert await AuthService(make.db).get_list() == [actor, target]
    assert await make.chats.count() == 0
