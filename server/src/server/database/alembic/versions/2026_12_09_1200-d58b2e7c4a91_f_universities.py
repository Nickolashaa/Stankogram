"""f_universities

Revision ID: d58b2e7c4a91
Revises: e3a6c1f9b2d4
Create Date: 2026-12-09 12:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "d58b2e7c4a91"
down_revision: Union[str, Sequence[str], None] = "e3a6c1f9b2d4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    ]


def upgrade() -> None:
    op.execute("DELETE FROM chats WHERE type = 'UNIVERSITY'")
    op.drop_constraint("ck_chats_university_group_name", "chats", type_="check")
    op.drop_constraint(op.f("uq_chats_university_group_name"), "chats", type_="unique")
    op.drop_column("chats", "university_group_name")

    op.create_table(
        "university_groups",
        sa.Column("title", sa.String(), nullable=False),
        *_timestamps(),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("title", name=op.f("uq_university_groups_title")),
    )

    op.add_column(
        "chats", sa.Column("university_group_id", sa.Integer(), nullable=True)
    )
    op.create_foreign_key(
        op.f("fk_chats_university_group_id_university_groups"),
        "chats",
        "university_groups",
        ["university_group_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_unique_constraint(
        op.f("uq_chats_university_group_id"), "chats", ["university_group_id"]
    )
    op.create_check_constraint(
        "ck_chats_university_group_id",
        "chats",
        "(type = 'UNIVERSITY') = (university_group_id IS NOT NULL)",
    )

    op.add_column(
        "users", sa.Column("university_group_id", sa.Integer(), nullable=True)
    )
    op.create_foreign_key(
        op.f("fk_users_university_group_id_university_groups"),
        "users",
        "university_groups",
        ["university_group_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_table(
        "queues",
        sa.Column("university_group_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(
            ["university_group_id"],
            ["university_groups.id"],
            name=op.f("fk_queues_university_group_id_university_groups"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "queue_members",
        sa.Column("queue_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        *_timestamps(),
        sa.ForeignKeyConstraint(
            ["queue_id"],
            ["queues.id"],
            name=op.f("fk_queue_members_queue_id_queues"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_queue_members_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("queue_id", "user_id", name="uq_queue_user"),
    )


def downgrade() -> None:
    op.drop_table("queue_members")
    op.drop_table("queues")

    op.drop_constraint(
        op.f("fk_users_university_group_id_university_groups"),
        "users",
        type_="foreignkey",
    )
    op.drop_column("users", "university_group_id")

    op.execute("DELETE FROM chats WHERE type = 'UNIVERSITY'")
    op.drop_constraint("ck_chats_university_group_id", "chats", type_="check")
    op.drop_constraint(op.f("uq_chats_university_group_id"), "chats", type_="unique")
    op.drop_constraint(
        op.f("fk_chats_university_group_id_university_groups"),
        "chats",
        type_="foreignkey",
    )
    op.drop_column("chats", "university_group_id")

    op.drop_table("university_groups")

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
