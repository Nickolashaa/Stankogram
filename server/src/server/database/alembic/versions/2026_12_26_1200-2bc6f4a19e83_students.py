"""Move academic group membership to student profiles."""

import sqlalchemy as sa
from alembic import op

revision = "2bc6f4a19e83"
down_revision = "c8de41250f3a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("LOCK TABLE users IN SHARE ROW EXCLUSIVE MODE")
    op.create_table(
        "students",
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "university_group_id",
            sa.Integer(),
            sa.ForeignKey("university_groups.id", ondelete="SET NULL"),
        ),
    )
    op.execute("""
        INSERT INTO students (user_id, university_group_id)
        SELECT id, university_group_id FROM users WHERE role = 'STUDENT'
    """)
    op.create_index(
        "ix_students_university_group_id", "students", ["university_group_id"]
    )

    # Older imports could enrol teachers. Remove only membership in their former
    # group's chat and queues, preserving messages and unrelated chat access.
    op.execute("""
        DELETE FROM chat_participants p USING users u, chats c
        WHERE u.role = 'TEACHER' AND p.user_id = u.id AND p.chat_id = c.id
          AND c.university_group_id = u.university_group_id
    """)
    op.execute("""
        WITH removed AS (
            DELETE FROM queue_members m USING users u, queues q
            WHERE u.role = 'TEACHER' AND m.user_id = u.id AND m.queue_id = q.id
              AND q.university_group_id = u.university_group_id
            RETURNING m.id, m.queue_id
        ), ranked AS (
            SELECT id, row_number() OVER (
                PARTITION BY queue_id ORDER BY position, id
            ) - 1 AS pos
            FROM queue_members
            WHERE queue_id IN (SELECT queue_id FROM removed)
              AND id NOT IN (SELECT id FROM removed)
        )
        UPDATE queue_members m SET position = r.pos FROM ranked r
        WHERE m.id = r.id AND m.position <> r.pos
    """)
    op.drop_column("users", "university_group_id")

    # A role change and its profile insert/delete are separate statements.
    # Check the final state of both tables at commit.
    op.execute("""
        CREATE FUNCTION check_student_role() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE
            ids integer[];
        BEGIN
            IF TG_TABLE_NAME = 'users' THEN
                ids := ARRAY[NEW.id];
            ELSE
                ids := ARRAY[OLD.user_id, NEW.user_id];
            END IF;
            IF EXISTS (
                SELECT FROM users u LEFT JOIN students s ON s.user_id = u.id
                WHERE u.id = ANY(ids)
                  AND (u.role = 'STUDENT') <> (s.user_id IS NOT NULL)
            ) THEN
                RAISE EXCEPTION 'Student profile does not match user role'
                    USING ERRCODE = '23514';
            END IF;
            RETURN NULL;
        END
        $$
    """)
    op.execute("""
        CREATE CONSTRAINT TRIGGER users_student_role
        AFTER INSERT OR UPDATE OF role ON users
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION check_student_role()
    """)
    op.execute("""
        CREATE CONSTRAINT TRIGGER students_user_role
        AFTER INSERT OR DELETE OR UPDATE OF user_id ON students
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION check_student_role()
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER users_student_role ON users")
    op.execute("DROP TRIGGER students_user_role ON students")
    op.execute("DROP FUNCTION check_student_role()")
    op.add_column(
        "users",
        sa.Column(
            "university_group_id",
            sa.Integer(),
            sa.ForeignKey("university_groups.id", ondelete="SET NULL"),
        ),
    )
    op.execute("""
        UPDATE users u SET university_group_id = s.university_group_id
        FROM students s WHERE s.user_id = u.id
    """)
    op.drop_table("students")
