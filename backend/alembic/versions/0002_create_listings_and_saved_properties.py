"""create listings and saved properties tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-22

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from app.listings.seed import load_listing_rows

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    listings = op.create_table(
        "listings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(60), nullable=False, unique=True),
        sa.Column("title_line_1", sa.String(80), nullable=False),
        sa.Column("title_line_2", sa.String(80), nullable=False),
        sa.Column("street", sa.String(120), nullable=False),
        sa.Column("city", sa.String(80), nullable=False),
        sa.Column("state_code", sa.String(2), nullable=False),
        sa.Column("property_type", sa.String(10), nullable=False),
        sa.Column("beds", sa.Float(), nullable=False),
        sa.Column("baths", sa.Float(), nullable=False),
        sa.Column("sqft", sa.Integer(), nullable=False),
        sa.Column("year_built", sa.Integer(), nullable=False),
        sa.Column("price", sa.Integer(), nullable=False),
        sa.Column("listed_on", sa.Date(), nullable=False),
        sa.Column("image", sa.String(200), nullable=False),
        sa.Column("image_position", sa.String(30), nullable=False),
        sa.Column("seller_url", sa.String(300), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_listings_state_code", "listings", ["state_code"])

    op.create_table(
        "saved_properties",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("city", sa.String(100), nullable=False),
        sa.Column("spec", sa.String(80), nullable=False),
        sa.Column("image", sa.String(200), nullable=False),
        sa.Column("price", sa.Float(), nullable=False),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("cash_flow", sa.Float(), nullable=False),
        sa.Column("cap_rate", sa.Float(), nullable=False),
        sa.Column("cash_on_cash", sa.Float(), nullable=False),
        sa.Column("dscr", sa.Float(), nullable=False),
        sa.Column("risk", sa.String(10), nullable=False),
        sa.Column("risk_score", sa.Integer(), nullable=False),
        sa.Column("profit_5_years", sa.Float(), nullable=False),
        sa.Column("score_parts", sa.JSON(), nullable=False),
        sa.Column("helps", sa.JSON(), nullable=False),
        sa.Column("hurts", sa.JSON(), nullable=False),
        sa.Column("tip", sa.String(300), nullable=False),
        sa.Column("analysis_input", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_saved_properties_user_id", "saved_properties", ["user_id"])

    op.bulk_insert(listings, load_listing_rows())


def downgrade() -> None:
    op.drop_index("ix_saved_properties_user_id", table_name="saved_properties")
    op.drop_table("saved_properties")
    op.drop_index("ix_listings_state_code", table_name="listings")
    op.drop_table("listings")
