"""create source and request tables"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "policy_versions",
        sa.Column("policy_id", sa.Text(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("request_type", sa.Text(), nullable=False),
        sa.Column("effective_from", sa.Date(), nullable=False),
        sa.Column("effective_to_exclusive", sa.Date(), nullable=True),
        sa.CheckConstraint(
            "effective_to_exclusive IS NULL OR effective_to_exclusive > effective_from",
            name=op.f("ck_policy_versions_period"),
        ),
        sa.PrimaryKeyConstraint("policy_id", "version", name=op.f("pk_policy_versions")),
    )
    op.create_table(
        "principals",
        sa.Column("principal_id", sa.Text(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("team_ids", sa.ARRAY(sa.Text()), nullable=False),
        sa.CheckConstraint(
            "role IN ('analyst', 'reviewer', 'operator')", name=op.f("ck_principals_role")
        ),
        sa.PrimaryKeyConstraint("principal_id", name=op.f("pk_principals")),
    )
    op.create_table(
        "requests",
        sa.Column("request_id", sa.Text(), nullable=False),
        sa.Column("team_id", sa.Text(), nullable=False),
        sa.Column("request_type", sa.Text(), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("service_date", sa.Date(), nullable=True),
        sa.Column("service_date_status", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "(service_date_status = 'CONFIRMED') = (service_date IS NOT NULL)",
            name=op.f("ck_requests_service_date_matches_status"),
        ),
        sa.CheckConstraint(
            "service_date_status IN ('CONFIRMED', 'UNKNOWN', 'DISPUTED')",
            name=op.f("ck_requests_service_date_status"),
        ),
        sa.PrimaryKeyConstraint("request_id", name=op.f("pk_requests")),
    )
    op.create_table(
        "source_versions",
        sa.Column("source_system", sa.Text(), nullable=False),
        sa.Column("document_id", sa.Text(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("document_type", sa.Text(), nullable=False),
        sa.Column("request_id", sa.Text(), nullable=True),
        sa.Column("case_reference", sa.Text(), nullable=True),
        sa.Column("team_id", sa.Text(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("content_hash", sa.Text(), nullable=False),
        sa.CheckConstraint("version >= 1", name=op.f("ck_source_versions_version")),
        sa.PrimaryKeyConstraint(
            "source_system", "document_id", "version", name=op.f("pk_source_versions")
        ),
    )
    op.create_table(
        "sync_state",
        sa.Column("source_system", sa.Text(), nullable=False),
        sa.Column("cursor", sa.Text(), nullable=True),
        sa.Column("last_result", sa.Text(), nullable=False),
        sa.Column("failure_code", sa.Text(), nullable=True),
        sa.Column("last_attempt_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_success_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "last_result IN ('RUNNING', 'SUCCEEDED', 'FAILED')",
            name=op.f("ck_sync_state_last_result"),
        ),
        sa.PrimaryKeyConstraint("source_system", name=op.f("pk_sync_state")),
    )
    op.create_table(
        "evidence_candidates",
        sa.Column("request_id", sa.Text(), nullable=False),
        sa.Column("source_system", sa.Text(), nullable=False),
        sa.Column("document_id", sa.Text(), nullable=False),
        sa.Column("considered_because", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["request_id"], ["requests.request_id"], name=op.f("fk_evidence_candidates_requests")
        ),
        sa.PrimaryKeyConstraint(
            "request_id", "source_system", "document_id", name=op.f("pk_evidence_candidates")
        ),
    )
    op.create_table(
        "passages",
        sa.Column("source_system", sa.Text(), nullable=False),
        sa.Column("document_id", sa.Text(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("passage_id", sa.Text(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["source_system", "document_id", "version"],
            [
                "source_versions.source_system",
                "source_versions.document_id",
                "source_versions.version",
            ],
            name=op.f("fk_passages_source_versions"),
        ),
        sa.PrimaryKeyConstraint(
            "source_system", "document_id", "version", "passage_id", name=op.f("pk_passages")
        ),
    )


def downgrade() -> None:
    op.drop_table("passages")
    op.drop_table("evidence_candidates")
    op.drop_table("sync_state")
    op.drop_table("source_versions")
    op.drop_table("requests")
    op.drop_table("principals")
    op.drop_table("policy_versions")
