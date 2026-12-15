import pytest

from server.enums.chats import ChatType
from server.services.exceptions import InvalidInput, ObjectAlreadyExists, ObjectNotFound
from server.services.universities import UniversityGroupService


@pytest.mark.parametrize(
    "kind,title,group",
    [
        (ChatType.PRIVATE, "named", None),
        (ChatType.PUBLIC, None, None),
        (ChatType.UNIVERSITY, None, 1),
        (ChatType.UNIVERSITY, "group", None),
        (ChatType.PUBLIC, "group", 1),
    ],
)
async def test_chat_type_constraints(make, kind, title, group):
    with pytest.raises(InvalidInput):
        await make.chats.create(type=kind, title=title, university_group_id=group)
    assert await make.chats.count() == 0


async def test_private_chat_has_two_fixed_participants(make):
    chat = await make.chat(private=True)
    first, second = await make.user(), await make.user()
    links = make.participants
    assert not await links.is_private_chat_exists(first.id, second.id)
    await make.participant(chat, first)
    await make.participant(chat, second)
    assert await links.is_private_chat_exists(second.id, first.id)
    with pytest.raises(InvalidInput):
        await make.participant(chat, await make.user())
    with pytest.raises(InvalidInput):
        await links.leave(chat.id, first.id)
    with pytest.raises(InvalidInput):
        await links.delete(chat.id, second.id)
    with pytest.raises(InvalidInput):
        await make.chats.update(chat.id, title="no")
    with pytest.raises(InvalidInput):
        await make.chats.delete(chat.id)
    assert await links.count(chat_id=chat.id) == 2


async def test_chat_search_by_group_peer_and_title(make):
    group = await make.group("Math")
    chat = await make.chat(group=group, title="Lecture")
    peer = await make.user(name="Mikhail")
    await make.participant(chat, peer)
    await make.chat(title="Other")
    for term in ("math", "MIK", "lect"):
        assert await make.chats.get_list(search_query=term) == [chat]
    assert (
        await make.chats.count(search_query="mik", search_exclude_user_id=peer.id) == 0
    )
    assert await make.chats.count(types=[ChatType.PUBLIC]) == 1
    assert await make.chats.count(type=ChatType.PRIVATE) == 0


async def test_admin_leaving_promotes_earliest_remaining_member(make):
    chat = await make.chat()
    admin, first, second = await make.user(), await make.user(), await make.user()
    await make.participant(chat, admin, admin=True)
    await make.participant(chat, first)
    await make.participant(chat, second, muted=True)
    links = make.participants
    await links.leave(chat.id, admin.id)
    assert await links.count(chat_id=chat.id, is_admin=True) == 1
    assert (await links.get_or_none(chat.id, first.id)).is_admin
    assert await links.count(chat_ids=[chat.id], is_muted=True) == 1
    with pytest.raises(ObjectNotFound):
        await links.leave(chat.id, admin.id)


async def test_group_uniqueness_and_cascades(db, make):
    groups = UniversityGroupService(db)
    first, second = await make.group("A"), await make.group("B")
    user = await make.user(group=first)
    chat = await make.chat(group=first)
    await make.participant(chat, user)
    await db.commit()
    with pytest.raises(ObjectAlreadyExists):
        await make.chat(group=first)
    await db.rollback()
    with pytest.raises(ObjectAlreadyExists):
        await groups.update(first.id, second.title)
    await db.rollback()
    assert await groups.get_list(ids=[first.id], search_query="a") == [first]
    with pytest.raises(InvalidInput):
        await make.participants.leave(chat.id, user.id)
    await groups.delete(first.id)
    assert await make.participants.count(user_id=user.id) == 0
    assert await make.chats.get_by_university_group_or_none(first.id) is None
