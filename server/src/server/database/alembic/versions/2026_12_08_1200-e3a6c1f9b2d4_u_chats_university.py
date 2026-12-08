"""u_chats_university

Revision ID: e3a6c1f9b2d4
Revises: b71d4e2a9c58
Create Date: 2026-12-08 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "e3a6c1f9b2d4"
down_revision: Union[str, Sequence[str], None] = "b71d4e2a9c58"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE chattype ADD VALUE IF NOT EXISTS 'UNIVERSITY'")

    op.add_column(
        "chats", sa.Column("university_group_name", sa.String(), nullable=True)
    )
    op.create_unique_constraint(
        op.f("uq_chats_university_group_name"), "chats", ["university_group_name"]
    )
    op.create_check_constraint(
        "ck_chats_university_group_name",
        "chats",
        "(type = 'UNIVERSITY') = (university_group_name IS NOT NULL)",
    )


def downgrade() -> None:
    op.execute("DELETE FROM chats WHERE type = 'UNIVERSITY'")
    op.drop_constraint("ck_chats_university_group_name", "chats", type_="check")
    op.drop_constraint(op.f("uq_chats_university_group_name"), "chats", type_="unique")
    op.drop_column("chats", "university_group_name")

    op.execute("ALTER TYPE chattype RENAME TO chattype_old")
    op.execute("CREATE TYPE chattype AS ENUM ('PRIVATE', 'PUBLIC')")
    op.execute(
        "ALTER TABLE chats ALTER COLUMN type TYPE chattype USING type::text::chattype"
    )
    op.execute("DROP TYPE chattype_old")
