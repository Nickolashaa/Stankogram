"""Bind schedule accounts independently for each teacher and subject."""

import sqlalchemy as sa
from alembic import op

revision = "c8de41250f3a"
down_revision = "a39b21ef5c62"
branch_labels = None
depends_on = None

TABLE = "schedule_teacher_subjects"


def upgrade() -> None:
    op.create_table(
        TABLE,
        sa.Column("teacher_id", sa.Integer(), sa.ForeignKey("schedule_teachers.id")),
        sa.Column("subject_id", sa.Integer(), sa.ForeignKey("subjects.id")),
        sa.Column(
            "user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")
        ),
        sa.PrimaryKeyConstraint("teacher_id", "subject_id"),
    )
    op.create_index("ix_schedule_teacher_subjects_user_id", TABLE, ["user_id"])
    op.execute("""
        INSERT INTO schedule_teacher_subjects (teacher_id, subject_id, user_id)
        SELECT DISTINCT t.id, l.subject_id, t.user_id
        FROM lessons l JOIN schedule_teachers t ON t.id = l.teacher_id
    """)
    # Keep bindings for previously published pairs even after a group was removed.
    op.execute("""
        INSERT INTO schedule_teacher_subjects (teacher_id, subject_id, user_id)
        SELECT DISTINCT t.id, s.id, t.user_id
        FROM schedule_imports i
        CROSS JOIN LATERAL jsonb_array_elements(i.report->'files') f
        CROSS JOIN LATERAL jsonb_array_elements(f->'records') r
        JOIN schedule_teachers t ON t.name = r->>'teacher'
        JOIN subjects s ON s.name = r->>'subject'
        WHERE i.status = 'PUBLISHED'
        ON CONFLICT DO NOTHING
    """)
    op.create_foreign_key(
        None,
        "lessons",
        TABLE,
        ["teacher_id", "subject_id"],
        ["teacher_id", "subject_id"],
    )
    op.drop_constraint(
        "fk_lessons_teacher_id_schedule_teachers", "lessons", type_="foreignkey"
    )
    op.drop_column("schedule_teachers", "user_id")


def downgrade() -> None:
    # A single signature cannot represent different accounts or a partial link.
    op.execute("""
        DO $$ BEGIN
            IF EXISTS (
                SELECT teacher_id FROM schedule_teacher_subjects
                GROUP BY teacher_id HAVING count(DISTINCT user_id) > 1
                    OR (count(user_id) > 0 AND count(user_id) < count(*))
            ) THEN
                RAISE EXCEPTION 'Resolve conflicting subject links before downgrade';
            END IF;
        END $$
    """)
    op.add_column(
        "schedule_teachers", sa.Column("user_id", sa.Integer(), nullable=True)
    )
    op.create_foreign_key(
        None, "schedule_teachers", "users", ["user_id"], ["id"], ondelete="SET NULL"
    )
    op.create_index("ix_schedule_teachers_user_id", "schedule_teachers", ["user_id"])
    op.execute("""
        UPDATE schedule_teachers t SET user_id = p.user_id
        FROM schedule_teacher_subjects p WHERE p.teacher_id = t.id
    """)
    op.create_foreign_key(None, "lessons", "schedule_teachers", ["teacher_id"], ["id"])
    op.drop_constraint(
        "fk_lessons_teacher_id_schedule_teacher_subjects", "lessons", type_="foreignkey"
    )
    op.drop_table(TABLE)
