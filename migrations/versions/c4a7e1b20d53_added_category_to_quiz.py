# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

"""added category to quiz

Revision ID: c4a7e1b20d53
Revises: 9d7fa2e6b24c
Create Date: 2026-12-23 20:00:00.000000

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "c4a7e1b20d53"
down_revision = "9d7fa2e6b24c"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("quiz", sa.Column("category", sa.String(length=40), nullable=True))


def downgrade() -> None:
    op.drop_column("quiz", "category")
