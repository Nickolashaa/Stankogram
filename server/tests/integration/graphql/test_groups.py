from datetime import UTC, datetime, timedelta

import pytest

from server.services.attachments import AttachmentService
from server.services.queues import QueueService
from server.services.universities import UniversityGroupService


async def test_manage_university_group(api, make):
    admin = await make.admin()
    field = """createUniversityChat(input:{title:"Lab",universityGroupTitle:"A"}){
        __typename ... on Chat { id type universityGroup {id title} }
    }"""
    chat = await api.mutate(field, admin, expect="Chat")
    await api.mutate(field, admin, expect="ObjectAlreadyExistsError")
    assert await make.chats.count() == 1
    assert chat["type"] == "UNIVERSITY"
    group = chat["universityGroup"]
    assert group["title"] == "A"
    await make.group("B")

    async def rename(id, title, expected):
        return await api.mutate(
            """updateUniversityGroup(id:$id,title:$title) {
              __typename ... on UniversityGroup {id title}
            }""",
            admin,
            declare="($id:Int!,$title:String!)",
            variables={"id": id, "title": title},
            expect=expected,
        )

    await rename(-1, "New", "ObjectNotFoundError")
    await rename(group["id"], "B", "ObjectAlreadyExistsError")
    updated = await rename(group["id"], "C", "UniversityGroup")
    assert updated["title"] == "C"
    groups = await api.query("universityGroups {__typename id title}", admin)
    assert [g["title"] for g in groups] == ["B", "C"]
    assert groups[1] == updated
    await api.mutate(
        f"deleteChat(chatId:{chat['id']}) {{__typename}}", admin, expect="Chat"
    )
    assert await UniversityGroupService(make.db).get_list(ids=[group["id"]]) == []


QUEUE_FIELDS = """ { __typename ... on Queue {
    id title universityGroupId members {position user {id}}
} }"""


async def test_queue_lifecycle(api, make):
    group = await make.group()
    chat = await make.chat(group=group)
    manager = await make.user(group=group)
    await make.participant(chat, manager, admin=True)
    other = await make.user(group=group)
    result = await api.mutate(
        f'createQueue(universityGroupId:{group.id},title:"Lab")' + QUEUE_FIELDS,
        manager,
        expect="Queue",
    )
    id = result["id"]
    result = await api.mutate(
        f'updateQueue(queueId:{id},title:"Next")' + QUEUE_FIELDS,
        manager,
        expect="Queue",
    )
    assert result["title"] == "Next"
    for actor in (manager, other):
        await api.mutate(
            f"joinQueue(queueId:{id})" + QUEUE_FIELDS, actor, expect="Queue"
        )
    await api.mutate(
        f"joinQueue(queueId:{id})" + QUEUE_FIELDS,
        other,
        expect="ObjectAlreadyExistsError",
    )
    moved = await api.mutate(
        f"moveQueueMember(queueId:{id},userId:{other.id},position:0)" + QUEUE_FIELDS,
        manager,
        expect="Queue",
    )
    assert moved["members"] == [
        dict(position=i, user={"id": u.id}) for i, u in enumerate([other, manager])
    ]
    queues = await api.query(
        f"queues(universityGroupId:{group.id})" + " {id members {position user {id}}}",
        other,
    )
    assert queues == [dict(id=id, members=moved["members"])]
    left = await api.mutate(
        f"leaveQueue(queueId:{id})" + QUEUE_FIELDS, other, expect="Queue"
    )
    assert left["members"] == [dict(position=0, user={"id": manager.id})]
    await api.mutate(
        f"leaveQueue(queueId:{id})" + QUEUE_FIELDS, other, expect="ObjectNotFoundError"
    )
    await api.mutate(
        f"deleteQueue(queueId:{id})" + QUEUE_FIELDS, manager, expect="Queue"
    )
    assert await QueueService(make.db).get_list(group.id) == []
    history = await api.query(
        f"chatHistory(chatId:{chat.id})"
        "{items {... on ChatServiceMessage {kind queueId fromPosition toPosition}}}",
        manager,
    )
    events = history["items"][::-1]
    assert [row["kind"] for row in events] == [
        "QUEUE_CREATED",
        "QUEUE_RENAMED",
        "QUEUE_JOINED",
        "QUEUE_JOINED",
        "QUEUE_MOVED",
        "QUEUE_LEFT",
        "QUEUE_DELETED",
    ]
    assert all(row["queueId"] == id for row in events)
    assert (events[4]["fromPosition"], events[4]["toPosition"]) == (2, 1)


@pytest.mark.parametrize("role", ["member", "other_group", "no_group"])
async def test_queue_rights(api, make, role):
    group = await make.group()
    await make.chat(group=group)
    queue = await make.queue(group)
    own = role == "member"
    actor = await make.user(
        group=group if own else await make.group() if role == "other_group" else None
    )
    if not own:
        await api.query(
            f"queues(universityGroupId:{group.id}) {{id}}",
            actor,
            error="not university group member",
        )
        await api.mutate(
            f"joinQueue(queueId:{queue.id})" + QUEUE_FIELDS,
            actor,
            expect="InvalidInputError",
        )
    for action in [
        f'createQueue(universityGroupId:{group.id},title:"bad")',
        f'updateQueue(queueId:{queue.id},title:"bad")',
        f"moveQueueMember(queueId:{queue.id},userId:{actor.id},position:0)",
        f"deleteQueue(queueId:{queue.id})",
    ]:
        await api.mutate(
            action + QUEUE_FIELDS, actor, error="not university group admin"
        )
    assert await QueueService(make.db).get_list(group.id) == [queue]


@pytest.mark.parametrize("case", ["past", "naive", "private", "member", "no_text"])
async def test_roll_call_rejected_without_partial_message(api, make, case):
    user, chat = await make.user(), await make.chat(private=case == "private")
    await make.participant(chat, user, admin=case != "member")
    attachment = await make.attachment(chat, user)
    deadline = datetime.now(UTC) + timedelta(days=-1 if case == "past" else 1)
    if case == "naive":
        deadline = deadline.replace(tzinfo=None)
    await api.send(
        user,
        chat.id,
        rollCallDeadline=deadline.isoformat(),
        text=" " if case == "no_text" else "Roll call",
        attachmentIds=[attachment.id],
        expect="InvalidInputError",
    )
    assert await make.messages.count() == 0
    assert await AttachmentService(make.db).get_list() == [attachment]


async def test_missing_group_and_queue_for_admin_and_member(api, make):
    admin, member = await make.admin(), await make.user()
    for action in [
        'createQueue(universityGroupId:-1,title:"X")',
        'updateQueue(queueId:-1,title:"X")',
        "deleteQueue(queueId:-1)",
    ]:
        await api.mutate(action + QUEUE_FIELDS, admin, expect="ObjectNotFoundError")
        await api.mutate(
            action + QUEUE_FIELDS, member, error="not university group admin"
        )
    assert await api.query("queues(universityGroupId:-1) {id}", admin) == []
