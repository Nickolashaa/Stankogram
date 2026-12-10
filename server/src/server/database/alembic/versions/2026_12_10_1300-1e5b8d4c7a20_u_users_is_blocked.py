"""u_users_is_blocked

Revision ID: 1e5b8d4c7a20
Revises: 7c3e9a1f5b62
Create Date: 2026-12-10 13:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "1e5b8d4c7a20"
down_revision: Union[str, Sequence[str], None] = "7c3e9a1f5b62"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "is_blocked",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "is_blocked")
