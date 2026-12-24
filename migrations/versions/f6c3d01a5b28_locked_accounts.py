# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

"""accounts can be locked and deleted

Revision ID: f6c3d01a5b28
Revises: e5b2c90f4a17
Create Date: 2026-12-24 18:00:00.000000

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "f6c3d01a5b28"
down_revision = "e5b2c90f4a17"
branch_labels = None
depends_on = None

# Without a rule, an account or a quiz with one of these rows couldn't be deleted
FOREIGN_KEYS = [
    ("fk_controller_users_id_user", "controller", "users", "user"),
    ("fk_rating_users_id_user", "rating", "users", "user"),
    ("fk_rating_quiz_id_quiz", "rating", "quiz", "quiz"),
]


def _recreate_foreign_keys(ondelete: str | None) -> None:
    for name, table, target, column in FOREIGN_KEYS:
        op.drop_constraint(name, table, type_="foreignkey")
        op.create_foreign_key(name, table, target, [column], ["id"], ondelete=ondelete)


def upgrade() -> None:
    op.add_column("users", sa.Column("locked", sa.Boolean(), nullable=False, server_default="0"))
    _recreate_foreign_keys("CASCADE")


def downgrade() -> None:
    _recreate_foreign_keys(None)
    op.drop_column("users", "locked")
