"""Shared message pins and chat service history."""

import sqlalchemy as sa
from alembic import op

revision = "4af218bc30de"
down_revision = "2bc6f4a19e83"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("messages", sa.Column("pinned_at", sa.DateTime(timezone=True)))
    op.create_index(
        "ix_messages_pinned",
        "messages",
        ["chat_id", "pinned_at", "id"],
        postgresql_where=sa.text("pinned_at IS NOT NULL"),
    )
    op.create_table(
        "chat_service_messages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "chat_id",
            sa.Integer(),
            sa.ForeignKey("chats.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("kind", sa.String(), nullable=False),
        sa.Column("encrypted_data", sa.String(), nullable=False),
        sa.Column(
            "message_id",
            sa.Integer(),
            sa.ForeignKey("messages.id", ondelete="SET NULL"),
        ),
        sa.Column("queue_id", sa.Integer()),
        sa.Column("roll_call_id", sa.Integer()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.clock_timestamp(),
        ),
    )
    op.create_index(
        "ix_chat_service_history",
        "chat_service_messages",
        ["chat_id", "created_at", "id"],
    )
    op.create_index(
        "ix_chat_service_message_id", "chat_service_messages", ["message_id"]
    )


def downgrade() -> None:
    op.drop_table("chat_service_messages")
    op.drop_index("ix_messages_pinned", table_name="messages")
    op.drop_column("messages", "pinned_at")
