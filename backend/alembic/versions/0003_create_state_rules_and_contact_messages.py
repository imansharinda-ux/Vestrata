"""create state rules and contact messages tables

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-24

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from app.rules_engine.seed import load_rule_rows

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    state_rules = op.create_table(
        "state_rules",
        sa.Column("code", sa.String(2), primary_key=True),
        sa.Column("rent_control", sa.Integer(), nullable=False),
        sa.Column("deposit_limit", sa.String(60), nullable=False),
        sa.Column("deposit_return_days", sa.Integer(), nullable=False),
        sa.Column("unpaid_rent_notice_days", sa.Integer(), nullable=False),
        sa.Column("entry_notice", sa.String(40), nullable=False),
        sa.Column("landlord_friendly", sa.Integer(), nullable=False),
        sa.Column("note", sa.String(300), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "contact_messages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("topic", sa.String(20), nullable=False),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("address", sa.String(200), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("send_copy", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    op.bulk_insert(state_rules, load_rule_rows())


def downgrade() -> None:
    op.drop_table("contact_messages")
    op.drop_table("state_rules")
