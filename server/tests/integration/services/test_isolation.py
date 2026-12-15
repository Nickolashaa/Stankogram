from sqlalchemy import select

from server.database.connection import session_maker
from server.database.models.universities import UniversityGroup


async def test_commit_and_rollback_are_scoped_to_test(db):
    titles = select(UniversityGroup.title)
    assert not (await db.scalars(titles)).all()
    db.add(UniversityGroup(title="committed"))
    await db.commit()
    db.add(UniversityGroup(title="discarded"))
    await db.flush()
    await db.rollback()
    assert (await db.scalars(titles)).all() == ["committed"]
    async with session_maker() as other:
        assert not (await other.scalars(titles)).all()
