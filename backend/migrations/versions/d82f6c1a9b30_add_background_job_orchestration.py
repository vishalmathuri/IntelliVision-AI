"""add background job orchestration fields

Revision ID: d82f6c1a9b30
Revises: c91e7a2d4f60
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "d82f6c1a9b30"
down_revision: str | Sequence[str] | None = "c91e7a2d4f60"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "processing_jobs",
        sa.Column("attempt_count", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "processing_jobs",
        sa.Column("max_attempts", sa.Integer(), server_default="4", nullable=False),
    )
    op.add_column(
        "processing_jobs",
        sa.Column(
            "available_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.add_column(
        "processing_jobs", sa.Column("worker_id", sa.String(length=100), nullable=True)
    )
    op.add_column(
        "processing_jobs",
        sa.Column("locked_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "processing_jobs",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )
    op.execute("UPDATE processing_jobs SET status = 'queued' WHERE status = 'pending'")
    op.alter_column("processing_jobs", "status", server_default="queued")
    op.create_index("ix_processing_jobs_status", "processing_jobs", ["status"])
    op.create_index(
        "ix_processing_jobs_available_at", "processing_jobs", ["available_at"]
    )
    op.create_index("ix_processing_jobs_locked_at", "processing_jobs", ["locked_at"])


def downgrade() -> None:
    op.drop_index("ix_processing_jobs_locked_at", table_name="processing_jobs")
    op.drop_index("ix_processing_jobs_available_at", table_name="processing_jobs")
    op.drop_index("ix_processing_jobs_status", table_name="processing_jobs")
    op.alter_column("processing_jobs", "status", server_default="pending")
    for column in (
        "updated_at",
        "locked_at",
        "worker_id",
        "available_at",
        "max_attempts",
        "attempt_count",
    ):
        op.drop_column("processing_jobs", column)
