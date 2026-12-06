"""create users table

Revision ID: 0001
Revises:
Create Date: 2026-11-20

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=True),
        sa.Column("google_id", sa.String(255), nullable=True, unique=True),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("username", sa.String(30), nullable=False),
        sa.Column("contact_email", sa.String(255), nullable=True),
        sa.Column("phone", sa.String(30), nullable=True),
        sa.Column("state", sa.String(60), nullable=True),
        sa.Column("city", sa.String(80), nullable=True),
        sa.Column("goal", sa.String(10), nullable=False, server_default="rent"),
        sa.Column("experience", sa.String(60), nullable=True),
        sa.Column("wants_emails", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("default_purpose", sa.String(10), nullable=False, server_default="rent"),
        sa.Column("default_down_payment", sa.Integer(), nullable=False, server_default="20"),
        sa.Column("default_loan_years", sa.Integer(), nullable=False, server_default="30"),
        sa.Column("email_settings", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_username", "users", ["username"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_users_username", table_name="users")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
