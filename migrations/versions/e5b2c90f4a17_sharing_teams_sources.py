# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

"""shared quizzes, teams, sources of images and anonymized results

Revision ID: e5b2c90f4a17
Revises: c4a7e1b20d53
Create Date: 2026-12-24 10:00:00.000000

"""

from alembic import op
import ormar
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "e5b2c90f4a17"
down_revision = "c4a7e1b20d53"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "quiz_shares",
        sa.Column("id", ormar.fields.sqlalchemy_uuid.CHAR(32), nullable=False),
        sa.Column("quiz", ormar.fields.sqlalchemy_uuid.CHAR(32), nullable=False),
        sa.Column("user", ormar.fields.sqlalchemy_uuid.CHAR(32), nullable=False),
        sa.Column("can_edit", sa.Boolean(), nullable=False, server_default="0"),
        sa.ForeignKeyConstraint(["quiz"], ["quiz.id"], name="fk_quiz_shares_quiz_id_quiz", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user"], ["users.id"], name="fk_quiz_shares_users_id_user", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("quiz", "user", name="uc_quiz_shares_quiz_user"),
    )
    op.add_column("game_results", sa.Column("teams", sa.JSON(), nullable=True))
    op.add_column("game_results", sa.Column("anonymized", sa.Boolean(), nullable=False, server_default="0"))
    op.add_column("storage_items", sa.Column("source", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("storage_items", "source")
    op.drop_column("game_results", "anonymized")
    op.drop_column("game_results", "teams")
    op.drop_table("quiz_shares")
