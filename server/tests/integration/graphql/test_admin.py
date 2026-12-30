from base64 import b64decode
from io import BytesIO

import pytest
from openpyxl import load_workbook

from server.services.auth import AuthService
from server.services.presence import PresenceService
from server.services.queues import QueueService
from tests.helpers.graphql import user_input
from tests.helpers.xlsx import spreadsheet


@pytest.mark.parametrize("change", ["create", "update"])
@pytest.mark.parametrize("conflict", ["email", "group"])
async def test_conflict_leaves_users_and_memberships_unchanged(
    api, make, change, conflict
):
    admin, user = await make.admin(), await make.user()
    data = (
        user_input(admin.email)
        if conflict == "email"
        else user_input("a@example.com", -1)
    )
    operation = (
        "userCreate(input:$input)"
        if change == "create"
        else f"userUpdate(id:{user.id}, input:$input)"
    )
    await api.mutate(
        operation + " {__typename}",
        admin,
        declare="($input:UserIn!)",
        variables={"input": data},
        expect="ObjectAlreadyExistsError"
        if conflict == "email"
        else "ObjectNotFoundError",
    )
    assert await AuthService(make.db).get_list() == [admin, user]
    assert await make.participants.count() == 0


@pytest.mark.parametrize("change", ["create", "update"])
async def test_teachers_cannot_be_assigned_a_group(api, make, change):
    group = await make.group()
    admin, student = await make.admin(), await make.user(group=group)
    operation = (
        "userCreate(input:$input)"
        if change == "create"
        else f"userUpdate(id:{student.id},input:$input)"
    )
    await api.mutate(
        operation + " {__typename}",
        admin,
        declare="($input:UserIn!)",
        variables={
            "input": user_input("other@example.com", group.id) | {"role": "TEACHER"}
        },
        expect="InvalidInputError",
    )
    assert await AuthService(make.db).get_list() == [admin, student]


async def test_change_to_teacher_leaves_group_chat_and_queue(api, make):
    group = await make.group()
    chat, queue = await make.chat(group=group), await make.queue(group)
    admin, student = await make.admin(), await make.user(group=group)
    await make.participant(chat, student)
    queues = QueueService(make.db)
    await queues.join(queue.id, student.id)
    result = await api.mutate(
        f"userUpdate(id:{student.id},input:$input)"
        " {__typename ... on User {role universityGroup {id}}}",
        admin,
        declare="($input:UserIn!)",
        variables={"input": user_input(student.email) | {"role": "TEACHER"}},
        expect="User",
    )
    assert result["role"] == "TEACHER"
    assert result["universityGroup"] is None
    assert await make.participants.get_or_none(chat.id, student.id) is None
    assert (await queues.get(queue.id)).members == []


async def test_download_template_and_import_multipart(api, make):
    group = await make.group()
    chat = await make.chat(group=group)
    admin = await make.admin()
    template = await api.query(
        "usersImportTemplate {__typename filename content}", admin, expect="XlsxFile"
    )
    assert template["filename"].endswith(".xlsx")
    book = load_workbook(BytesIO(b64decode(template["content"])))
    sheet = book["Сотрудники"]
    headers = [cell.value for cell in sheet[1][:3]]
    assert headers == ["Фамилия", "Имя", "Отчество — если есть"]
    row = ["Иванова", "Анна", "Петровна", "a@example.com", "STUDENT", group.title]
    sheet.append(row)
    sheet.append(row)
    output = BytesIO()
    book.save(output)
    result = await api.mutate(
        """usersImport(file:$file) {__typename ... on UsersImportReport {
          succeeded failed total file {content filename}
        }}""",
        admin,
        upload=("users.xlsx", output.getvalue()),
        expect="UsersImportReport",
    )
    assert (result["total"], result["succeeded"], result["failed"]) == (2, 1, 1)
    report = load_workbook(BytesIO(b64decode(result["file"]["content"])))
    sheet = report["Сотрудники"]
    assert [cell.value for cell in sheet[1][:3]] == headers
    assert [cell.value for cell in sheet[2][:3]] == row[:3]
    assert sheet["G3"].value == "Ошибка"
    user = await AuthService(make.db).get_by_email("a@example.com")
    assert user.full_name == "Иванова Анна Петровна"
    assert await make.participants.get_or_none(chat.id, user.id)
    await api.login(user.email, report["Сотрудники"]["H2"].value)
    history = await api.query(
        f"chatHistory(chatId:{chat.id})"
        "{items {... on ChatServiceMessage {kind amount}}}",
        user,
    )
    assert history["items"] == [{"kind": "MEMBERS_IMPORTED", "amount": 1}]


@pytest.mark.parametrize("content", [b"bad", spreadsheet()])
async def test_bad_import_does_not_create_users(api, make, content):
    admin = await make.admin()
    await api.mutate(
        "usersImport(file:$file) {__typename}",
        admin,
        upload=("users.xlsx", content),
        expect="InvalidInputError",
    )
    assert await AuthService(make.db).get_list() == [admin]


@pytest.mark.parametrize("days,expected", [(0, 1), (3, 3), (100, 90)])
async def test_stats_interval_and_online_excludes_blocked(
    api, make, redis, days, expected
):
    admin = await make.admin()
    blocked = await make.user(is_blocked=True)
    service = PresenceService(redis)
    async with service.track(admin.id), service.track(blocked.id):
        result = await api.query(
            """adminStats(days:$days,timezone:"Unknown") {
              __typename users {online total blocked} messagesByDay {date count}
              messages {total} chats {private} attachments {totalSize} topChats {title}
            }""",
            admin,
            declare="($days:Int!)",
            variables={"days": days},
            expect="AdminStats",
        )
    assert result["users"] == dict(online=1, total=2, blocked=1)
    assert len(result["messagesByDay"]) == expected
    assert result["messages"]["total"] == result["attachments"]["totalSize"] == 0
    assert result["topChats"] == []


async def test_top_chats_omits_private_conversations(api, make):
    group = await make.group()
    university = await make.chat(group=group, title="Lecture")
    admin = await make.admin()
    await make.message(university, admin)
    await make.message(await make.chat(private=True), admin)
    stats = await api.query(
        """adminStats(timezone:"Europe/Moscow") {
          messages {total today week activeUsersWeek}
          topChats {chatId title type universityGroupTitle messages}
        }""",
        admin,
    )
    assert stats["messages"] == dict(total=2, today=2, week=2, activeUsersWeek=1)
    assert stats["topChats"] == [
        dict(
            chatId=university.id,
            title="Lecture",
            type="UNIVERSITY",
            universityGroupTitle=group.title,
            messages=1,
        )
    ]


async def test_manage_student_group_independently_of_account(api, make):
    admin = await make.admin()
    first, second = await make.group(), await make.group()
    old_chat, new_chat = await make.chat(group=first), await make.chat(group=second)
    account = user_input("student@example.com")
    del account["universityGroupId"]
    created = await api.mutate(
        "userCreate(input:$input) {__typename ... on CreatedUser {user {id}}}",
        admin,
        declare="($input:UserIn!)",
        variables={"input": account},
        expect="CreatedUser",
    )
    user_id = created["user"]["id"]

    async def assign(group_id, expect="User"):
        return await api.mutate(
            """studentGroupUpdate(userId:$user,groupId:$group) {
                __typename ... on User {name universityGroup {id}}
            }""",
            admin,
            declare="($user:Int!,$group:Int)",
            variables={"user": user_id, "group": group_id},
            expect=expect,
        )

    await assign(first.id)
    queue = await make.queue(first)
    queues = QueueService(make.db)
    await queues.join(queue.id, user_id)
    account["name"] = "Updated"
    edited = await api.mutate(
        f"userUpdate(id:{user_id},input:$input) "
        "{__typename ... on User {universityGroup {id}}}",
        admin,
        declare="($input:UserIn!)",
        variables={"input": account},
        expect="User",
    )
    assert edited["universityGroup"]["id"] == first.id
    await assign(-1, "ObjectNotFoundError")
    assert await make.participants.get_or_none(old_chat.id, user_id)
    assert len((await queues.get(queue.id)).members) == 1
    moved = await assign(second.id)
    assert moved["name"] == "Updated"
    assert moved["universityGroup"]["id"] == second.id
    assert (await queues.get(queue.id)).members == []
    assert await make.participants.get_or_none(old_chat.id, user_id) is None
    assert await make.participants.get_or_none(new_chat.id, user_id)
    assert (await assign(None))["universityGroup"] is None
    assert await make.participants.get_or_none(new_chat.id, user_id) is None


async def test_student_group_rejects_teacher_and_omitted_group(api, make):
    admin = await make.admin()
    group = await make.group()
    student = await make.user(group=group)
    for args in [f"userId:{admin.id},groupId:{group.id}", f"userId:{student.id}"]:
        await api.mutate(
            f"studentGroupUpdate({args}) {{__typename}}",
            admin,
            expect="InvalidInputError",
        )
    assert await AuthService(make.db).get(student.id) == student
