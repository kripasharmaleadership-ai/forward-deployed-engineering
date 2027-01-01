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


class ForbiddenActionError(AsteriaError):
    """The user may see this packet, but their role may not do this."""

    code = "FORBIDDEN_ACTION"
    next_action = "Ask someone with the right role to do this."


class RevisionConflictError(AsteriaError):
    code = "REVISION_CONFLICT"
    next_action = "Reload the latest version before saving."

    def __init__(self, what: str = "This packet") -> None:
        super().__init__(f"{what} changed while you were working. Nothing was saved.")


class InvalidStateError(AsteriaError):
    code = "INVALID_STATE"
    next_action = "Reload the packet to see its current state."


class EvidenceChangedError(AsteriaError):
    code = "EVIDENCE_CHANGED"
    next_action = "Prepare the draft again, check the gaps, and then submit."


class SourceNotCheckedError(AsteriaError):
    """We could not look, so there is no known gap that a person could acknowledge."""

    code = "SOURCE_NOT_CHECKED"
    next_action = "Import the documents again, then prepare the draft again."


class GapsNotAcknowledgedError(AsteriaError):
    code = "GAPS_NOT_ACKNOWLEDGED"
    next_action = "Read and confirm every gap in the list, then submit again."


class InputError(AsteriaError):
    code = "INVALID_INPUT"
    next_action = "Correct the value and try again."


class KeyReusedError(AsteriaError):
    code = "IDEMPOTENCY_CONFLICT"
    next_action = "Reload the page and try again."


class ContentWithheldError(AsteriaError):
    code = "CONTENT_WITHHELD"
    next_action = "Return the packet, or ask your team lead about access."


class ApprovalError(AsteriaError):
    code = "NOT_APPROVED"
    next_action = "Read the current text, and approve it if it is right."


class ProposalExpiredError(AsteriaError):
    code = "PROPOSAL_EXPIRED"
    next_action = "Save the text again to check it against the evidence, and then approve it."


class GapClosedError(AsteriaError):
    code = "GAP_CLOSED"
    next_action = "Reload the request to see its current gaps. Cancel a follow-up you do not need."


class DuplicateFollowUpError(AsteriaError):
    code = "FOLLOW_UP_EXISTS"
    next_action = "Open the existing follow-up. Cancel it first if you need a new one."


class LimitReachedError(AsteriaError):
    code = "LIMIT_REACHED"
    next_action = "Approve the last version, or cancel it and start again."


class ProviderUnavailableError(AsteriaError):
    code = "PROVIDER_UNAVAILABLE"
    next_action = "Any saved draft is unchanged. Try again later."
    retryable = True


class OutputValidationError(AsteriaError):
    """The draft failed a check. `reason` is a safe code and never contains the draft."""

    code = "OUTPUT_VALIDATION_FAILED"
    next_action = "Any saved draft is unchanged. Try again, or prepare the packet by hand."
    retryable = True

    def __init__(self, reason: str) -> None:
        super().__init__(
            "The draft could not be verified against its sources. No new draft was saved."
        )
        self.reason = reason


class DatabaseUnavailableError(AsteriaError):
    """The database did not answer. An action that was running may or may not have been saved."""

    code = "DATABASE_UNAVAILABLE"
    next_action = (
        "Wait, then reload the page and check what was saved before you repeat an action. "
        "If it continues, contact support with this reference."
    )
    retryable = True

    def __init__(self) -> None:
        super().__init__("The database did not answer.")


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


class SourceTimeoutError(SourceUnavailableError):
    """We stopped waiting. This says nothing about whether a document exists."""

    code = "SOURCE_TIMEOUT"


class SourceDeniedError(SourceError):
    code = "SOURCE_DENIED"
    next_action = "Trying again will not help. Ask the source owner to check the approved access."


class SourceResponseError(SourceError):
    """The source answered, but the answer breaks the agreed contract."""

    code = "SOURCE_RESPONSE_INVALID"
    next_action = "Do not guess the missing value. Ask the source owner about the change."
