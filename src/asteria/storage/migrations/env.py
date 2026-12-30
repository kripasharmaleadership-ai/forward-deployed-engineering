"""Alembic entry point. The application passes in an open connection."""

from alembic import context

from asteria.storage.tables import Base

context.configure(connection=context.config.attributes["connection"], target_metadata=Base.metadata)
with context.begin_transaction():
    context.run_migrations()
