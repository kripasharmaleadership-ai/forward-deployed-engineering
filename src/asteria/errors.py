"""Errors that tell the user what happened and what to do next."""


class AsteriaError(Exception):
    """An expected failure with a stable code and a useful next action."""

    code = "ERROR"
    next_action = "Contact support."
    retryable = False

    def __init__(self, message: str, next_action: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        if next_action is not None:
            self.next_action = next_action


class ConfigurationError(AsteriaError):
    code = "CONFIGURATION"
    next_action = "Check the settings in your .env file."


class NotFoundError(AsteriaError):
    """Used for both missing and forbidden items, so a reply never reveals which one it is."""

    code = "NOT_FOUND"
    next_action = "Check the ID. If you need access, ask your team lead."


class NotEvidenceError(AsteriaError):
    """The user may see the record, but it cannot support this request."""

    code = "NOT_EVIDENCE_FOR_REQUEST"
    next_action = "Do not use this record. Run the evidence command to see any open gap."


class SyncConflictError(AsteriaError):
    code = "SYNC_CONFLICT"
    next_action = "Wait for the other import to finish, then run the import again."
    retryable = True


class ContentConflictError(AsteriaError):
    """The source reused an ID and version for different content."""

    code = "SOURCE_CONTENT_CONFLICT"
    next_action = "Do not import again. Ask the source owner which content is correct."


class SourceError(AsteriaError):
    code = "SOURCE_ERROR"


class SourceUnavailableError(SourceError):
    code = "SOURCE_UNAVAILABLE"
    next_action = "Evidence already stored is safe. Try again later."
    retryable = True


class SourceDeniedError(SourceError):
    code = "SOURCE_DENIED"
    next_action = "Trying again will not help. Ask the source owner to check the approved access."


class SourceResponseError(SourceError):
    """The source answered, but the answer breaks the agreed contract."""

    code = "SOURCE_RESPONSE_INVALID"
    next_action = "Do not guess the missing value. Ask the source owner about the change."
