"""The agreement that every draft provider follows."""

from typing import Protocol

from asteria.domain.draft import DraftContext


class DraftProvider(Protocol):
    @property
    def mode(self) -> str:
        """Shown to users, such as "mock"."""

    @property
    def config_version(self) -> str: ...

    def generate(self, context: DraftContext) -> str:
        """Return a draft as JSON. The caller checks it before anyone can use it."""
