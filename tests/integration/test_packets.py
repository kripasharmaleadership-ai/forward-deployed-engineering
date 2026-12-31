import json
import socket
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

from asteria.adapters.mock_provider import MockProvider
from asteria.adapters.synthetic import (
    SOURCE_NAME,
    NotResponding,
    SyntheticSource,
    build_source,
    load_items,
)
from asteria.config import Settings
from asteria.domain.draft import DraftContext
from asteria.domain.packet import Completeness, Lifecycle
from asteria.errors import (
    AsteriaError,
    ContentWithheldError,
    EvidenceChangedError,
    ForbiddenActionError,
    GapsNotAcknowledgedError,
    InputError,
    InvalidStateError,
    KeyReusedError,
    NotEvidenceError,
    NotFoundError,
    OutputValidationError,
    ProviderUnavailableError,
    RevisionConflictError,
    SourceNotCheckedError,
    SourceUnavailableError,
)
from asteria.services.evidence import EvidenceService
from asteria.services.packets import LeaveOut, Outcome, PacketService
from asteria.services.sync import sync


class ScriptedProvider:
    """A test-only provider that answers with whatever a test gives it."""

    mode = "test"
    config_version = "test"

    def __init__(self, answer: str | AsteriaError) -> None:
        self.answer = answer
        self.seen: list[DraftContext] = []

    def generate(self, context: DraftContext) -> str:
        self.seen.append(context)
        if isinstance(self.answer, AsteriaError):
            raise self.answer
        return self.answer


def _submit(packets: PacketService, request_id: str, key: str = "submit-1") -> Outcome:
    draft = packets.draft("nina", request_id, key="draft-1")
    view = packets.packet("nina", draft.packet_id)
    return packets.submit(
        "nina",
        draft.packet_id,
        key=key,
        expected_change=draft.change,
        acknowledged_gaps=[g.gap_id for g in view.snapshot.gaps],
    )


def _return(packets: PacketService, sent: Outcome, reason: str = "Explain the policy.") -> Outcome:
    return packets.review(
        "reviewer-a",
        sent.packet_id,
        key=f"return-{sent.revision}",
        revision=sent.revision,
        outcome="RETURNED",
        reason=reason,
    )


def _count(engine: Engine, table: str) -> int:
    with engine.connect() as connection:
        return int(connection.scalar(text(f"SELECT count(*) FROM {table}")) or 0)  # noqa: S608


def _changed(settings: Settings, document_id: str, **change: Any) -> SyntheticSource:
    documents = load_items(settings.sample_data / "documents.json")
    old = next(d for d in documents if d["document_id"] == document_id)
    new = {**old, "document_version": old["document_version"] + 1, **change}
    return SyntheticSource([*documents, new])


# The three journeys


def test_ac01_routine_draft_uses_the_historical_policy(packets: PacketService) -> None:
    draft = packets.draft("nina", "REQ-104", key="draft-1")
    view = packets.packet("nina", draft.packet_id)
    assert (view.lifecycle, view.completeness) == (Lifecycle.DRAFT, Completeness.COMPLETE)
    assert view.snapshot.policy == "POL-EVID v1"
    quotes = {q.label: q.quote for c in view.claims for q in c.citations}
    assert quotes["REC-402 v1"] == "Service date: 18 December 2025."
    assert quotes["POL-EVID v1"].startswith("This version applies to services from 1 January 2025")
    assert view.provider_mode == "mock"


def test_ac02_and_ac11_partial_packet_needs_every_gap_confirmed(packets: PacketService) -> None:
    draft = packets.draft("nina", "REQ-103", key="draft-1")
    view = packets.packet("nina", draft.packet_id)
    assert view.completeness is Completeness.PARTIAL
    assert view.snapshot.service_date is None
    assert view.snapshot.policy is None
    assert {g.item for g in view.snapshot.gaps} == {"Service confirmation", "Service date"}
    assert "December 2025" not in view.model_dump_json()

    gaps = [g.gap_id for g in view.snapshot.gaps]
    for wrong in ([], gaps[:1], [*gaps, "another"]):
        with pytest.raises(GapsNotAcknowledgedError):
            packets.submit(
                "nina",
                draft.packet_id,
                key="submit-1",
                expected_change=draft.change,
                acknowledged_gaps=wrong,
            )
    sent = packets.submit(
        "nina",
        draft.packet_id,
        key="submit-1",
        expected_change=draft.change,
        acknowledged_gaps=gaps,
    )
    done = packets.review(
        "reviewer-a", sent.packet_id, key="review-1", revision=1, outcome="REVIEWED"
    )
    # Finishing the review does not supply the evidence.
    assert (done.lifecycle, done.completeness) == (Lifecycle.REVIEWED, Completeness.PARTIAL)
    after = packets.packet("reviewer-a", sent.packet_id)
    assert after.snapshot.gaps == view.snapshot.gaps
    assert after.snapshot.service_date is None


def test_ac03_two_matching_policies_are_shown_and_none_is_chosen(
    packets: PacketService, stocked: Engine
) -> None:
    with stocked.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO policy_versions "
                "VALUES ('POL-EVID-ALT', 1, 'EVIDENCE_REVIEW', '2025-12-01', NULL)"
            )
        )
    draft = packets.draft("nina", "REQ-104", key="draft-1")
    view = packets.packet("nina", draft.packet_id)
    assert (view.snapshot.policy, view.completeness) == (None, Completeness.PARTIAL)
    gap = view.snapshot.gaps[0]
    assert (gap.item, gap.owner) == ("Applicable policy version", "Policy owner")
    assert "POL-EVID v1, POL-EVID-ALT v1" in gap.next_action


def test_ac07_return_and_correct(packets: PacketService) -> None:
    sent = _submit(packets, "REQ-104")
    original = packets.packet("nina", sent.packet_id, 1)
    returned = _return(packets, sent, "Say why the 2025 policy applies to a 2026 request.")
    second = packets.draft("nina", "REQ-104", key="draft-2", expected_change=returned.change)
    assert (second.revision, second.lifecycle) == (2, Lifecycle.DRAFT)
    noted = packets.save_note(
        "nina",
        second.packet_id,
        expected_change=second.change,
        note="The service date decides, not the received date.",
    )
    packets.submit(
        "nina",
        second.packet_id,
        key="submit-2",
        expected_change=noted.change,
        acknowledged_gaps=[],
    )
    first = packets.packet("reviewer-a", sent.packet_id, 1)
    assert first.review is not None
    assert first.review.reason == "Say why the 2025 policy applies to a 2026 request."
    assert (first.snapshot, first.claims, first.analyst_note) == (
        original.snapshot,
        original.claims,
        "",
    )
    latest = packets.packet("reviewer-a", sent.packet_id)
    assert (latest.revision, latest.note_by) == (2, "nina")
    history = packets.history("reviewer-a", sent.packet_id)
    assert [(r.revision, r.lifecycle.value) for r in history.revisions] == [
        (1, "RETURNED"),
        (2, "SUBMITTED"),
    ]


# Submitted work stays as it was


def test_the_database_refuses_to_change_a_submitted_revision(
    packets: PacketService, stocked: Engine
) -> None:
    sent = _submit(packets, "REQ-104")
    for statement in (
        "UPDATE packet_revisions SET analyst_note = 'changed'",
        "UPDATE packet_revisions SET lifecycle = 'DRAFT', submitted_at = NULL",
        "UPDATE packet_revisions SET lifecycle = 'REVIEWED', claims = '[]'",
        "DELETE FROM packet_revisions",
    ):
        with pytest.raises(IntegrityError), stocked.begin() as connection:
            connection.execute(text(statement))
    assert packets.packet("nina", sent.packet_id).lifecycle is Lifecycle.SUBMITTED


def test_new_evidence_after_a_review_changes_nothing_and_says_what_to_do(
    packets: PacketService, stocked: Engine, settings: Settings
) -> None:
    sent = _submit(packets, "REQ-104")
    done = packets.review(
        "reviewer-a", sent.packet_id, key="review-1", revision=1, outcome="REVIEWED"
    )
    before = packets.packet("nina", sent.packet_id).snapshot
    sync(stocked, build_source(settings.sample_data, "new-version"))
    with pytest.raises(InvalidStateError) as stopped:
        packets.draft("nina", "REQ-104", key="draft-2", expected_change=done.change)
    assert "new evidence" in stopped.value.next_action
    assert packets.packet("nina", sent.packet_id).snapshot == before


def test_only_a_draft_can_be_edited(packets: PacketService) -> None:
    sent = _submit(packets, "REQ-104")
    with pytest.raises(InvalidStateError):
        packets.save_note("nina", sent.packet_id, expected_change=sent.change, note="Late")
    with pytest.raises(InvalidStateError):
        packets.draft("nina", "REQ-104", key="draft-2", expected_change=sent.change)
    _return(packets, sent)
    with pytest.raises(InvalidStateError):
        packets.review("reviewer-a", sent.packet_id, key="x", revision=1, outcome="REVIEWED")


def test_syn_015_a_new_source_version_does_not_change_the_packet(
    packets: PacketService, stocked: Engine, settings: Settings
) -> None:
    sent = _submit(packets, "REQ-104")
    before = packets.packet("reviewer-a", sent.packet_id)
    sync(stocked, build_source(settings.sample_data, "new-version"))
    after = packets.packet("reviewer-a", sent.packet_id)
    assert (after.snapshot, after.claims) == (before.snapshot, before.claims)
    assert (before.newer_sources, after.newer_sources) == ([], ["REC-402 v2"])


def test_history_survives_when_a_record_moves_to_another_request(
    packets: PacketService, stocked: Engine, settings: Settings, evidence: EvidenceService
) -> None:
    sent = _submit(packets, "REQ-104")
    before = packets.packet("nina", sent.packet_id)
    sync(stocked, _changed(settings, "REC-402", request_id="REQ-118"))
    with pytest.raises(NotEvidenceError):  # today's evidence no longer includes it
        evidence.passage("nina", "REQ-104", "REC-402", 1, "p2")
    assert packets.packet("nina", sent.packet_id).claims == before.claims


# A gap confirmation belongs to the evidence that the analyst saw


def test_changed_evidence_needs_a_new_draft_before_submission(
    packets: PacketService, stocked: Engine, settings: Settings
) -> None:
    draft = packets.draft("nina", "REQ-103", key="draft-1")
    view = packets.packet("nina", draft.packet_id)
    assert not view.evidence_changed
    # Someone links REC-501 at the source, so one of the confirmed gaps no longer exists.
    sync(stocked, _changed(settings, "REC-501", request_id="REQ-103"))
    assert packets.packet("nina", draft.packet_id).evidence_changed
    with pytest.raises(EvidenceChangedError):
        packets.submit(
            "nina",
            draft.packet_id,
            key="submit-1",
            expected_change=draft.change,
            acknowledged_gaps=[g.gap_id for g in view.snapshot.gaps],
        )
    again = packets.draft("nina", "REQ-103", key="draft-2", expected_change=draft.change)
    gaps = packets.packet("nina", again.packet_id).snapshot.gaps
    assert [g.item for g in gaps] == ["Service date"]


def test_an_unchecked_source_blocks_submission(
    db: Engine, evidence: EvidenceService, settings: Settings
) -> None:
    packets = PacketService(db, evidence, MockProvider())
    with pytest.raises(SourceUnavailableError):
        sync(db, NotResponding(build_source(settings.sample_data)), sleep=lambda _: None)
    draft = packets.draft("nina", "REQ-104", key="draft-1")
    gaps = packets.packet("nina", draft.packet_id).snapshot.gaps
    with pytest.raises(SourceNotCheckedError):
        packets.submit(
            "nina",
            draft.packet_id,
            key="submit-1",
            expected_change=draft.change,
            acknowledged_gaps=[g.gap_id for g in gaps],
        )


# Repeated and conflicting actions


def test_ac08_a_second_click_has_one_effect(packets: PacketService, stocked: Engine) -> None:
    draft = packets.draft("nina", "REQ-104", key="draft-1")
    assert packets.draft("nina", "REQ-104", key="draft-1") == draft
    assert _count(stocked, "generation_attempts") == 1

    def click(gaps: list[str]) -> Outcome:
        return packets.submit(
            "nina",
            draft.packet_id,
            key="submit-1",
            expected_change=draft.change,
            acknowledged_gaps=gaps,
        )

    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(click, [[]] * 4))
    assert all(r == results[0] for r in results)
    with pytest.raises(KeyReusedError):
        click(["something else"])
    events = [e.event_type for e in packets.history("nina", draft.packet_id).events]
    assert events == ["DRAFT_PREPARED", "SUBMITTED"]


def test_a_repeated_review_returns_the_first_result(packets: PacketService) -> None:
    sent = _submit(packets, "REQ-104")
    first = _return(packets, sent)
    assert _return(packets, sent) == first
    with pytest.raises(KeyReusedError):
        _return(packets, sent, "A different reason")


def test_two_first_drafts_at_once_make_one_packet(packets: PacketService, stocked: Engine) -> None:
    def start(key: str) -> str:
        try:
            packets.draft("nina", "REQ-104", key=key)
        except RevisionConflictError:
            return "conflict"
        return "saved"

    with ThreadPoolExecutor(2) as pool:
        results = sorted(pool.map(start, ["first-key", "second-key"]))
    assert results == ["conflict", "saved"]
    assert _count(stocked, "packets") == 1


def test_ac10_an_old_copy_cannot_overwrite_newer_work(packets: PacketService) -> None:
    draft = packets.draft("nina", "REQ-104", key="draft-1")
    packets.save_note("nina", draft.packet_id, expected_change=draft.change, note="First tab")
    with pytest.raises(RevisionConflictError):
        packets.save_note("nina", draft.packet_id, expected_change=draft.change, note="Second tab")
    with pytest.raises(RevisionConflictError):
        packets.submit(
            "nina",
            draft.packet_id,
            key="submit-1",
            expected_change=draft.change,
            acknowledged_gaps=[],
        )
    with pytest.raises(RevisionConflictError):
        packets.draft("nina", "REQ-104", key="draft-2", expected_change=draft.change)
    assert packets.packet("nina", draft.packet_id).analyst_note == "First tab"


# Failed drafts


@pytest.mark.parametrize(
    ("answer", "error", "code"),
    [
        (ProviderUnavailableError("No answer."), ProviderUnavailableError, "PROVIDER_UNAVAILABLE"),
        ("not json", OutputValidationError, "BAD_STRUCTURE"),
        (json.dumps({"claims": []}), OutputValidationError, "POLICY_NOT_EXPLAINED"),
    ],
)
def test_ac05_and_ac06_a_failed_attempt_keeps_the_saved_draft(
    packets: PacketService,
    stocked: Engine,
    evidence: EvidenceService,
    answer: str | AsteriaError,
    error: type[AsteriaError],
    code: str,
) -> None:
    draft = packets.draft("nina", "REQ-104", key="draft-1")
    before = packets.packet("nina", draft.packet_id)
    broken = PacketService(stocked, evidence, ScriptedProvider(answer))
    with pytest.raises(error):
        broken.draft("nina", "REQ-104", key="draft-2", expected_change=draft.change)
    assert packets.packet("nina", draft.packet_id) == before
    with stocked.connect() as connection:
        rows = connection.execute(
            text("SELECT attempt_id, status, failure_code FROM generation_attempts ORDER BY status")
        ).all()
    assert [(r.status, r.failure_code) for r in rows] == [("FAILED", code), ("SUCCEEDED", None)]
    assert packets.attempt("nina", rows[0].attempt_id).failure_code == code
    # The same key may be tried again, because nothing was saved the first time.
    packets.draft("nina", "REQ-104", key="draft-2", expected_change=draft.change)


def test_a_failed_correction_does_not_start_a_revision(
    packets: PacketService, stocked: Engine, evidence: EvidenceService
) -> None:
    returned = _return(packets, _submit(packets, "REQ-104"))
    broken = PacketService(stocked, evidence, ScriptedProvider("{}"))
    with pytest.raises(OutputValidationError):
        broken.draft("nina", "REQ-104", key="draft-2", expected_change=returned.change)
    view = packets.packet("nina", returned.packet_id)
    assert (view.latest_revision, view.lifecycle) == (1, Lifecycle.RETURNED)


def test_an_interrupted_attempt_is_closed_at_start_up(
    packets: PacketService, stocked: Engine
) -> None:
    draft = packets.draft("nina", "REQ-104", key="draft-1")
    with stocked.begin() as connection:
        connection.execute(text("UPDATE generation_attempts SET status = 'PENDING'"))
    assert packets.interrupt_unfinished() == 1
    assert packets.attempt("nina", str(draft.attempt_id)).failure_code == "INTERRUPTED"
    assert packets.interrupt_unfinished() == 0


def test_ac12_the_mock_opens_no_network_connection(
    packets: PacketService, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(*_: object) -> None:
        raise AssertionError("The mock tried to use the network.")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    assert packets.draft("nina", "REQ-104", key="draft-1").lifecycle is Lifecycle.DRAFT


# What a person may see and do


@pytest.mark.parametrize("user", ["analyst-b", "operator", "nobody"])
def test_ac04_other_teams_get_the_same_answer_as_for_no_packet(
    packets: PacketService, user: str
) -> None:
    sent = _submit(packets, "REQ-104")
    attempts = [
        lambda p: packets.packet(user, p),
        lambda p: packets.history(user, p),
        lambda p: packets.export(user, p),
        lambda p: packets.save_note(user, p, expected_change=1, note="x"),
        lambda p: packets.submit(user, p, key="k", expected_change=1, acknowledged_gaps=[]),
        lambda p: packets.review(user, p, key="k", revision=1, outcome="REVIEWED"),
    ]
    for attempt in attempts:
        messages = []
        for packet_id in (sent.packet_id, "no-such-packet"):
            with pytest.raises(NotFoundError) as caught:
                attempt(packet_id)
            messages.append(caught.value.message)
        assert messages == ["This packet was not found."] * 2
    with pytest.raises(NotFoundError):
        packets.draft(user, "REQ-104", key="k", expected_change=sent.change)


def test_roles_have_different_actions(packets: PacketService) -> None:
    sent = _submit(packets, "REQ-104")
    with pytest.raises(ForbiddenActionError):
        packets.review("nina", sent.packet_id, key="k", revision=1, outcome="REVIEWED")
    with pytest.raises(ForbiddenActionError):
        packets.save_note("reviewer-a", sent.packet_id, expected_change=sent.change, note="x")
    with pytest.raises(ForbiddenActionError):
        packets.draft("reviewer-a", "REQ-104", key="k", expected_change=sent.change)
    with pytest.raises(ForbiddenActionError):
        packets.submit(
            "reviewer-a",
            sent.packet_id,
            key="k",
            expected_change=sent.change,
            acknowledged_gaps=[],
        )


def test_a_reviewer_does_not_see_work_in_progress(packets: PacketService) -> None:
    draft = packets.draft("nina", "REQ-104", key="draft-1")
    assert packets.packet_for("reviewer-a", "REQ-104") is None
    for call in (packets.packet, packets.history):
        with pytest.raises(NotFoundError):
            call("reviewer-a", draft.packet_id)
    sent = packets.submit(
        "nina",
        draft.packet_id,
        key="submit-1",
        expected_change=draft.change,
        acknowledged_gaps=[],
    )
    returned = _return(packets, sent)
    packets.draft("nina", "REQ-104", key="draft-2", expected_change=returned.change)
    view = packets.packet("reviewer-a", draft.packet_id)
    assert (view.revision, view.latest_revision) == (1, 1)
    with pytest.raises(NotFoundError):
        packets.packet("reviewer-a", draft.packet_id, 2)
    item = next(i for i in packets.requests("reviewer-a").items if i.request_id == "REQ-104")
    assert (item.revision, item.lifecycle) == (1, Lifecycle.RETURNED)


def test_a_return_needs_a_reason(packets: PacketService) -> None:
    sent = _submit(packets, "REQ-104")
    with pytest.raises(InputError):
        _return(packets, sent, "   ")
    assert packets.packet("nina", sent.packet_id).lifecycle is Lifecycle.SUBMITTED


def test_the_request_list_shows_only_the_users_team(packets: PacketService) -> None:
    page = packets.requests("nina", limit=3)
    assert [i.request_id for i in page.items] == ["REQ-101", "REQ-102", "REQ-103"]
    rest = packets.requests("nina", after=str(page.next_after))
    assert [i.request_id for i in rest.items] == ["REQ-104", "REQ-105", "REQ-106", "REQ-118"]
    assert rest.next_after is None
    assert [i.request_id for i in packets.requests("analyst-b").items] == ["REQ-201"]


def test_access_taken_away_later_also_applies_to_old_packets(
    packets: PacketService, stocked: Engine, settings: Settings
) -> None:
    sent = _submit(packets, "REQ-104")
    sync(stocked, _changed(settings, "REC-402", team_id="team-b"))
    view = packets.packet("reviewer-a", sent.packet_id)
    assert view.content_withheld
    assert "REC-402" not in view.model_dump_json()
    assert "18 December 2025" not in " ".join(q.quote for c in view.claims for q in c.citations)
    with pytest.raises(ContentWithheldError):
        packets.review("reviewer-a", sent.packet_id, key="k", revision=1, outcome="REVIEWED")
    _return(packets, sent)  # sending it back is still possible


# Records that are left out


def test_ac15_wrong_request_records_never_reach_the_provider(
    stocked: Engine, evidence: EvidenceService
) -> None:
    provider = ScriptedProvider("{}")
    with pytest.raises(OutputValidationError):
        PacketService(stocked, evidence, provider).draft("nina", "REQ-103", key="draft-1")
    context = provider.seen[0]
    assert [s.label for s in context.sources] == ["REC-301 v1"]
    sent = context.model_dump_json()
    assert "REC-302" not in sent
    assert "December 2025" not in sent


def test_syn_018_leaving_out_a_required_record_keeps_its_gap_open(packets: PacketService) -> None:
    draft = packets.draft("nina", "REQ-104", key="draft-1")
    choice = LeaveOut("REC-401", 1, "The scan is not readable.")
    changed = packets.draft(
        "nina", "REQ-104", key="draft-2", expected_change=draft.change, leave_out=[choice]
    )
    assert changed.completeness is Completeness.PARTIAL
    # A later draft keeps the choice until the analyst takes it back.
    again = packets.draft("nina", "REQ-104", key="draft-3", expected_change=changed.change)
    view = packets.packet("nina", again.packet_id)
    assert [g.item for g in view.snapshot.gaps] == ["Intake record"]
    assert all(q.document_id != "REC-401" for c in view.claims for q in c.citations)
    sent = packets.submit(
        "nina",
        again.packet_id,
        key="submit-1",
        expected_change=again.change,
        acknowledged_gaps=[g.gap_id for g in view.snapshot.gaps],
    )
    seen = packets.packet("reviewer-a", sent.packet_id).snapshot.exclusions
    mine = next(e for e in seen if e.document_id == "REC-401")
    assert (mine.version, mine.reason, mine.excluded_by) == (1, "The scan is not readable.", "nina")
    assert {e.label: e.excluded_by for e in seen if e is not mine} == {
        "REC-403 v1": "RULE",
        "POL-EVID v2": "RULE",
    }


def test_a_record_can_be_used_again(packets: PacketService) -> None:
    out = packets.draft(
        "nina", "REQ-104", key="draft-1", leave_out=[LeaveOut("REC-401", 1, "Not readable.")]
    )
    back = packets.draft("nina", "REQ-104", key="draft-2", expected_change=out.change, leave_out=[])
    assert back.completeness is Completeness.COMPLETE


@pytest.mark.parametrize(
    ("choice", "error"),
    [
        (LeaveOut("REC-401", 1, " "), InputError),
        (LeaveOut("REC-403", 1, "Not ours"), NotEvidenceError),
        (LeaveOut("POL-EVID", 1, "I prefer version 2"), NotEvidenceError),
        (LeaveOut("REC-902", 1, "Restricted"), NotEvidenceError),
        (LeaveOut("REC-999", 1, "Unknown"), NotEvidenceError),
    ],
)
def test_some_choices_are_refused(
    packets: PacketService, choice: LeaveOut, error: type[AsteriaError]
) -> None:
    with pytest.raises(error) as caught:
        packets.draft("nina", "REQ-104", key="draft-1", leave_out=[choice])
    assert choice.document_id not in caught.value.message


def test_a_restricted_record_is_not_mentioned_in_a_packet(
    packets: PacketService, stocked: Engine
) -> None:
    with stocked.begin() as connection:
        connection.execute(
            text("INSERT INTO evidence_candidates VALUES ('REQ-104', :source, 'REC-902', 'Test')"),
            {"source": SOURCE_NAME},
        )
        connection.execute(
            text("UPDATE principals SET team_ids = '{team-a,team-b}' WHERE principal_id = 'nina'")
        )
    # Nina may now see REC-902, but the reviewer may not. The packet follows the request's team.
    sent = _submit(packets, "REQ-104")
    assert "REC-902" not in packets.packet("nina", sent.packet_id).model_dump_json()
    assert "REC-902" not in packets.packet("reviewer-a", sent.packet_id).model_dump_json()
