"""name the follow-up in the history, and record refused attempts"""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Older rows stay empty. We cannot know which follow-up they were about, so we do not guess.
    op.add_column("audit_events", sa.Column("follow_up_id", sa.Text(), nullable=True))
    op.add_column("audit_events", sa.Column("follow_up_version", sa.Integer(), nullable=True))
    op.create_foreign_key(
        op.f("fk_audit_events_follow_up_versions"),
        "audit_events",
        "follow_up_versions",
        ["follow_up_id", "follow_up_version"],
        ["follow_up_id", "version"],
    )
    op.create_check_constraint(
        op.f("ck_audit_events_follow_up_has_version"),
        "audit_events",
        "(follow_up_id IS NULL) = (follow_up_version IS NULL)",
    )
    op.create_table(
        "refusals",
        sa.Column("refusal_id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("actor_id", sa.Text(), nullable=False),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("trace_id", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "code IN ('NOT_FOUND', 'FORBIDDEN_ACTION')", name=op.f("ck_refusals_code")
        ),
        sa.PrimaryKeyConstraint("refusal_id", name=op.f("pk_refusals")),
    )


def downgrade() -> None:
    op.drop_table("refusals")
    op.drop_constraint(op.f("ck_audit_events_follow_up_has_version"), "audit_events")
    op.drop_constraint(op.f("fk_audit_events_follow_up_versions"), "audit_events")
    op.drop_column("audit_events", "follow_up_version")
    op.drop_column("audit_events", "follow_up_id")
