"""Check one person's journey in a running release, and that someone else is still refused.

    python operations/journey.py --url http://127.0.0.1:8000
    python operations/journey.py --url http://127.0.0.1:8000 --write

Without --write it changes no work, but its refused request is recorded. With --write it submits a
packet for REQ-104, and prepares a draft and a simulated follow-up for REQ-103. Use --write
only with a practice database that has no packets.
"""

import argparse
import sys
import uuid
from typing import Any

import httpx

API = "/api/v1"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    failed = []

    def check(name: str, passed: bool, seen: object = "") -> None:
        print(f"{'PASS' if passed else 'FAIL'}  {name}" + ("" if passed else f"  (saw: {seen})"))
        if not passed:
            failed.append(name)

    with httpx.Client(base_url=args.url, timeout=15) as web:

        def ask(
            user: str, method: str, path: str, body: Any = None, key: str = ""
        ) -> httpx.Response:
            headers = {"X-Practice-User": user, "Idempotency-Key": key or uuid.uuid4().hex}
            return web.request(method, API + path, json=body, headers=headers)

        try:
            ready = web.get("/health/ready")
        except httpx.HTTPError as error:
            print(f"FAIL  the application did not answer ({type(error).__name__})")
            return 1
        check("the application is ready", ready.status_code == 200, ready.status_code)

        opened = ask("nina", "GET", "/requests/REQ-104")
        found = opened.json() if opened.status_code == 200 else {}
        used = [r["document"] for r in found.get("used", [])]
        check("Nina can open REQ-104", opened.status_code == 200, opened.status_code)
        check("the documents were checked", found.get("source_checked") is True, "not checked")
        check("the service confirmation REC-402 is there", any("REC-402" in d for d in used), used)
        check("the 2025 policy applies", found.get("policy") == "POL-EVID v1", found.get("policy"))

        other = ask("analyst-b", "GET", "/requests/REQ-104")
        check("team B is refused", other.status_code == 404, other.status_code)
        check("the refusal shows nothing", "REC-" not in other.text, "a record name")

        if args.write and not failed:
            _write(ask, check)
    print(f"\n{'FAILED: ' + str(len(failed)) if failed else 'Every check passed.'}")
    return 1 if failed else 0


def _write(ask: Any, check: Any) -> None:
    drafted = ask("nina", "POST", "/requests/REQ-104/drafts", {})
    check("Nina can prepare a draft", drafted.status_code == 201, drafted.status_code)
    if drafted.status_code != 201:
        return
    draft = drafted.json()
    packet = f"/packets/{draft['packet_id']}"
    change = {"expected_change": draft["change"], "acknowledged_gaps": []}
    sent = ask("nina", "POST", f"{packet}/submit", change)
    check("Nina can submit it", sent.status_code == 200, sent.status_code)
    review = {"revision": 1, "outcome": "REVIEWED"}
    own = ask("nina", "POST", f"{packet}/reviews", review)
    check("Nina cannot review it", own.status_code == 403, own.status_code)
    other = ask("analyst-b", "GET", f"{packet}/revisions/1")
    check("team B cannot open it", other.status_code == 404, other.status_code)
    seen = ask("reviewer-a", "GET", f"{packet}/revisions/1")
    check("the reviewer can open it", seen.status_code == 200, seen.status_code)

    draft = ask("nina", "POST", "/requests/REQ-103/drafts", {}).json()
    note = {"expected_change": draft.get("change"), "analyst_note": "Waiting for the date."}
    saved = ask("nina", "PATCH", f"/packets/{draft.get('packet_id')}/draft", note)
    check("Nina can save a note", saved.status_code == 200, saved.status_code)
    path = "/requests/REQ-103/follow-ups"
    gap = ask("nina", "GET", path).json()["gaps"][0]["gap_id"]
    item = ask("nina", "POST", path, {"gap_id": gap}).json()
    path = f"/follow-ups/{item['follow_up_id']}"
    digest = ask("nina", "GET", path).json()["digest"]
    ask("nina", "POST", f"{path}/approve", {"version": 1, "digest": digest})
    key = uuid.uuid4().hex
    first = ask("nina", "POST", f"{path}/enqueue", {"version": 1}, key)
    again = ask("nina", "POST", f"{path}/enqueue", {"version": 1}, key)
    check("a follow-up is recorded", first.status_code == 200, first.status_code)
    check("sending it again changes nothing", first.text == again.text, again.status_code)


if __name__ == "__main__":
    sys.exit(main())
