"""add department and timestamps

Revision ID: 7f0db6c4adc9
Revises: 5dcff5ad9e62
Create Date: 2026-11-13 15:23:29.527366

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "7f0db6c4adc9"
down_revision: str | Sequence[str] | None = "5dcff5ad9e62"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""

    # 1. Create departments table.
    op.create_table(
        "departments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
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
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    # 2. Add timestamp columns to existing tables.
    for table in ("attendance", "classes", "students", "teachers", "timetable"):
        op.add_column(
            table,
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("now()"),
                nullable=False,
            ),
        )
        op.add_column(
            table,
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("now()"),
                nullable=False,
            ),
        )

    # 3. Add nullable department_id columns initially.
    op.add_column(
        "students",
        sa.Column("department_id", sa.Integer(), nullable=True),
    )
    op.add_column(
        "teachers",
        sa.Column("department_id", sa.Integer(), nullable=True),
    )

    # 4. Create the default department.
    op.execute(
        """
        INSERT INTO departments (name)
        VALUES ('Unassigned')
        """
    )

    # 5. Assign existing students and teachers to Unassigned.
    op.execute(
        """
        UPDATE students
        SET department_id = (
            SELECT id FROM departments
            WHERE name = 'Unassigned'
        )
        WHERE department_id IS NULL
        """
    )

    op.execute(
        """
        UPDATE teachers
        SET department_id = (
            SELECT id FROM departments
            WHERE name = 'Unassigned'
        )
        WHERE department_id IS NULL
        """
    )

    # 6. Create named foreign key constraints.
    op.create_foreign_key(
        "fk_students_department_id_departments",
        "students",
        "departments",
        ["department_id"],
        ["id"],
    )

    op.create_foreign_key(
        "fk_teachers_department_id_departments",
        "teachers",
        "departments",
        ["department_id"],
        ["id"],
    )

    # 7. Enforce NOT NULL after existing records have been backfilled.
    op.alter_column(
        "students",
        "department_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    op.alter_column(
        "teachers",
        "department_id",
        existing_type=sa.Integer(),
        nullable=False,
    )


def downgrade() -> None:
    """Downgrade schema."""

    # 1. Remove foreign key constraints.
    op.drop_constraint(
        "fk_teachers_department_id_departments",
        "teachers",
        type_="foreignkey",
    )

    op.drop_constraint(
        "fk_students_department_id_departments",
        "students",
        type_="foreignkey",
    )

    # 2. Remove department_id columns.
    op.drop_column("teachers", "department_id")
    op.drop_column("students", "department_id")

    # 3. Remove timestamp columns.
    for table in ("attendance", "classes", "students", "teachers", "timetable"):
        op.drop_column(table, "updated_at")
        op.drop_column(table, "created_at")

    # 4. Remove the departments table.
    op.drop_table("departments")
