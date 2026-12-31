"""create packet tables"""

from datetime import datetime

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

# After submission only one change is allowed: SUBMITTED becomes REVIEWED or RETURNED.
PROTECT = """
CREATE FUNCTION protect_submitted_revision() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.lifecycle = 'DRAFT' AND TG_OP = 'UPDATE' THEN
        RETURN NEW;
    END IF;
    IF TG_OP = 'UPDATE' AND OLD.lifecycle = 'SUBMITTED'
        AND NEW.lifecycle IN ('REVIEWED', 'RETURNED')
        AND to_jsonb(NEW) - 'lifecycle' = to_jsonb(OLD) - 'lifecycle' THEN
        RETURN NEW;
    END IF;
    RAISE EXCEPTION 'A saved packet revision cannot be changed or deleted'
        USING ERRCODE = 'integrity_constraint_violation';
END
$$
"""


def _text(name: str, nullable: bool = False) -> sa.Column[str]:
    return sa.Column(name, sa.Text(), nullable=nullable)


def _time(name: str, nullable: bool = False) -> sa.Column[datetime]:
    return sa.Column(name, sa.DateTime(timezone=True), nullable=nullable)


def upgrade() -> None:
    op.create_table(
        "packets",
        _text("packet_id"),
        _text("request_id"),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("change", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["request_id"], ["requests.request_id"], name=op.f("fk_packets_requests")
        ),
        sa.PrimaryKeyConstraint("packet_id", name=op.f("pk_packets")),
        sa.UniqueConstraint("request_id", name=op.f("uq_packets_request_id")),
    )
    op.create_table(
        "packet_revisions",
        _text("packet_id"),
        sa.Column("revision", sa.Integer(), nullable=False),
        _text("lifecycle"),
        _text("completeness"),
        _text("provider_mode"),
        sa.Column("snapshot", postgresql.JSONB(), nullable=False),
        sa.Column("claims", postgresql.JSONB(), nullable=False),
        _text("analyst_note"),
        _text("note_by", nullable=True),
        sa.Column("acknowledged_gaps", sa.ARRAY(sa.Text()), nullable=False),
        _text("created_by"),
        _time("created_at"),
        _text("submitted_by", nullable=True),
        _time("submitted_at", nullable=True),
        sa.CheckConstraint(
            "lifecycle IN ('DRAFT', 'SUBMITTED', 'RETURNED', 'REVIEWED')",
            name=op.f("ck_packet_revisions_lifecycle"),
        ),
        sa.CheckConstraint(
            "completeness IN ('COMPLETE', 'PARTIAL')",
            name=op.f("ck_packet_revisions_completeness"),
        ),
        sa.CheckConstraint(
            "(lifecycle = 'DRAFT') = (submitted_at IS NULL)",
            name=op.f("ck_packet_revisions_submitted_at_matches_lifecycle"),
        ),
        sa.ForeignKeyConstraint(
            ["packet_id"], ["packets.packet_id"], name=op.f("fk_packet_revisions_packets")
        ),
        sa.PrimaryKeyConstraint("packet_id", "revision", name=op.f("pk_packet_revisions")),
    )
    op.execute(PROTECT)
    op.execute(
        "CREATE TRIGGER protect_submitted_revision BEFORE UPDATE OR DELETE ON packet_revisions "
        "FOR EACH ROW EXECUTE FUNCTION protect_submitted_revision()"
    )
    op.create_table(
        "reviews",
        _text("packet_id"),
        sa.Column("revision", sa.Integer(), nullable=False),
        _text("reviewer_id"),
        _text("outcome"),
        _text("reason"),
        _time("created_at"),
        sa.CheckConstraint("outcome IN ('REVIEWED', 'RETURNED')", name=op.f("ck_reviews_outcome")),
        sa.CheckConstraint(
            "outcome = 'REVIEWED' OR btrim(reason) <> ''",
            name=op.f("ck_reviews_return_needs_reason"),
        ),
        sa.ForeignKeyConstraint(
            ["packet_id", "revision"],
            ["packet_revisions.packet_id", "packet_revisions.revision"],
            name=op.f("fk_reviews_packet_revisions"),
        ),
        sa.PrimaryKeyConstraint("packet_id", "revision", name=op.f("pk_reviews")),
    )
    op.create_table(
        "generation_attempts",
        _text("attempt_id"),
        _text("request_id"),
        _text("started_by"),
        _text("mode"),
        _text("config_version"),
        _text("status"),
        _text("failure_code", nullable=True),
        _time("started_at"),
        _time("finished_at", nullable=True),
        sa.CheckConstraint(
            "status IN ('PENDING', 'SUCCEEDED', 'FAILED')",
            name=op.f("ck_generation_attempts_status"),
        ),
        sa.CheckConstraint(
            "(status = 'FAILED') = (failure_code IS NOT NULL)",
            name=op.f("ck_generation_attempts_failure_code"),
        ),
        sa.ForeignKeyConstraint(
            ["request_id"], ["requests.request_id"], name=op.f("fk_generation_attempts_requests")
        ),
        sa.PrimaryKeyConstraint("attempt_id", name=op.f("pk_generation_attempts")),
    )
    op.create_table(
        "idempotency_keys",
        _text("principal_id"),
        _text("action"),
        _text("resource"),
        _text("key"),
        _text("payload_hash"),
        sa.Column("outcome", postgresql.JSONB(), nullable=False),
        _time("created_at"),
        sa.PrimaryKeyConstraint(
            "principal_id", "action", "resource", "key", name=op.f("pk_idempotency_keys")
        ),
    )
    op.create_table(
        "audit_events",
        sa.Column("event_id", sa.Integer(), sa.Identity(always=True), nullable=False),
        _text("request_id"),
        _text("team_id"),
        _text("actor_id"),
        _text("event_type"),
        sa.Column("revision", sa.Integer(), nullable=True),
        _text("result"),
        _text("trace_id"),
        _time("created_at"),
        sa.ForeignKeyConstraint(
            ["request_id"], ["requests.request_id"], name=op.f("fk_audit_events_requests")
        ),
        sa.PrimaryKeyConstraint("event_id", name=op.f("pk_audit_events")),
    )


def downgrade() -> None:
    op.drop_table("audit_events")
    op.drop_table("idempotency_keys")
    op.drop_table("generation_attempts")
    op.drop_table("reviews")
    op.drop_table("packet_revisions")
    op.drop_table("packets")
    op.execute("DROP FUNCTION protect_submitted_revision()")
