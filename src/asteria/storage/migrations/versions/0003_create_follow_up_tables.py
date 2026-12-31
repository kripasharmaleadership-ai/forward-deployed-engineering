"""create follow-up tables"""

from datetime import datetime

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

# Versions and approvals never change. A queue item may only be cancelled, and only once.
PROTECT = """
CREATE FUNCTION protect_follow_up() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'UPDATE' AND TG_TABLE_NAME = 'queue_items' THEN
        IF to_jsonb(OLD) ->> 'cancelled_at' IS NULL
            AND to_jsonb(NEW) - 'cancelled_at' - 'cancelled_by'
              = to_jsonb(OLD) - 'cancelled_at' - 'cancelled_by' THEN
            RETURN NEW;
        END IF;
    END IF;
    RAISE EXCEPTION 'This follow-up record cannot be changed or deleted'
        USING ERRCODE = 'integrity_constraint_violation';
END
$$
"""
PROTECTED = ("follow_up_versions", "follow_up_approvals", "queue_items")


def _text(name: str, nullable: bool = False) -> sa.Column[str]:
    return sa.Column(name, sa.Text(), nullable=nullable)


def _number(name: str) -> sa.Column[int]:
    return sa.Column(name, sa.Integer(), nullable=False)


def _time(name: str, nullable: bool = False) -> sa.Column[datetime]:
    return sa.Column(name, sa.DateTime(timezone=True), nullable=nullable)


def upgrade() -> None:
    op.create_table(
        "follow_ups",
        _text("follow_up_id"),
        _text("request_id"),
        _text("gap_item"),
        _text("target"),
        _text("state"),
        _number("version"),
        _number("change"),
        _text("created_by"),
        _time("created_at"),
        sa.CheckConstraint(
            "state IN ('PROPOSED', 'APPROVED', 'ENQUEUED', 'CANCELLED')",
            name=op.f("ck_follow_ups_state"),
        ),
        sa.CheckConstraint(
            "target IN ('Source owner', 'Request-system owner', 'Policy owner')",
            name=op.f("ck_follow_ups_target"),
        ),
        sa.ForeignKeyConstraint(
            ["request_id"], ["requests.request_id"], name=op.f("fk_follow_ups_requests")
        ),
        sa.PrimaryKeyConstraint("follow_up_id", name=op.f("pk_follow_ups")),
    )
    op.create_table(
        "follow_up_versions",
        _text("follow_up_id"),
        _number("version"),
        _text("gap_id"),
        _text("body"),
        _text("evidence"),
        _text("digest"),
        _text("created_by"),
        _time("created_at"),
        _time("expires_at"),
        sa.ForeignKeyConstraint(
            ["follow_up_id"],
            ["follow_ups.follow_up_id"],
            name=op.f("fk_follow_up_versions_follow_ups"),
        ),
        sa.PrimaryKeyConstraint("follow_up_id", "version", name=op.f("pk_follow_up_versions")),
    )
    op.create_table(
        "follow_up_approvals",
        _text("follow_up_id"),
        _number("version"),
        _text("digest"),
        _text("approved_by"),
        _time("approved_at"),
        sa.ForeignKeyConstraint(
            ["follow_up_id", "version"],
            ["follow_up_versions.follow_up_id", "follow_up_versions.version"],
            name=op.f("fk_follow_up_approvals_follow_up_versions"),
        ),
        sa.PrimaryKeyConstraint("follow_up_id", "version", name=op.f("pk_follow_up_approvals")),
    )
    op.create_table(
        "queue_items",
        _text("queue_item_id"),
        _text("follow_up_id"),
        _number("version"),
        _text("request_id"),
        _text("gap_item"),
        _text("recorded_by"),
        _time("recorded_at"),
        _text("cancelled_by", nullable=True),
        _time("cancelled_at", nullable=True),
        sa.CheckConstraint(
            "(cancelled_by IS NULL) = (cancelled_at IS NULL)",
            name=op.f("ck_queue_items_cancelled"),
        ),
        # No item can exist without an approval of exactly this version.
        sa.ForeignKeyConstraint(
            ["follow_up_id", "version"],
            ["follow_up_approvals.follow_up_id", "follow_up_approvals.version"],
            name=op.f("fk_queue_items_follow_up_approvals"),
        ),
        sa.PrimaryKeyConstraint("queue_item_id", name=op.f("pk_queue_items")),
        sa.UniqueConstraint("follow_up_id", name=op.f("uq_queue_items_follow_up_id")),
    )
    op.create_index(
        "one_open_item_per_gap",
        "queue_items",
        ["request_id", "gap_item"],
        unique=True,
        postgresql_where=sa.text("cancelled_at IS NULL"),
    )
    op.execute(PROTECT)
    for table in PROTECTED:
        op.execute(
            f"CREATE TRIGGER protect_{table} BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION protect_follow_up()"
        )


def downgrade() -> None:
    for table in ("queue_items", "follow_up_approvals", "follow_up_versions", "follow_ups"):
        op.drop_table(table)
    op.execute("DROP FUNCTION protect_follow_up()")
