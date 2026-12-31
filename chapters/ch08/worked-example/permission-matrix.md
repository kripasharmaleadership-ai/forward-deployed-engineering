# Permission matrix: Arjun's version

*This lists every address in the application. A test fails if somebody adds a page without adding it to the check for other teams. For the API, it fails if the number of addresses changes.*

- **Identity comes from:** the practice user that someone chooses. **This is not a sign-in**
- **Role and team come from:** the database, and never from the browser
- **A refused person sees:** "not found", if they may not know that the item exists. If they may see the item but not do this, they see "only the analyst can do this", or the reason
- **Status:** every row was RUN AND PASSED on 31 December 2026, with practice users on one computer. No security specialist has reviewed any row

## The users in the tests

| User | Role | Team |
|---|---|---|
| nina, analyst-a | Analyst | A |
| reviewer-a | Reviewer | A |
| analyst-b | Analyst | B |
| operator | Operator: runs the service, and may not open evidence | |
| nobody | A name that does not exist | |

## Reading

Analysts and reviewers may read their own team's items. The operator, the other team, and unknown names get "not found".

| Action | Page | API, after `/api/v1` | Special rule | Tests |
|---|---|---|---|---|
| List requests | `GET /` | `GET /requests` | Another team's requests are left out, without a count | T1, T3, T6 |
| Request and gaps | `GET /requests/{id}` | `GET /requests/{id}` | | T1, T3 |
| Exact source passage | None | `GET /sources/{id}/excerpts/{id}` | It must also be evidence for this request | T3, T7 |
| Packet or one revision | `GET /packets/{id}` | `GET /packets/{id}/revisions/{n}` | A reviewer does not see a draft | T1, T3, T8 |
| History | `GET /packets/{id}/history` | `GET /packets/{id}/history` | A reviewer sees submitted revisions and follow-ups | T1, T3, T8 |
| Download | Link to the API | `GET /packets/{id}/export` | Checked again for each download | T3, T4, T9 |
| Result of a draft attempt | None | `GET /attempts/{id}` | Analysts only | T3 |
| Follow-ups for a request | `GET /requests/{id}/follow-ups` | the same | | T1, T3 |
| One follow-up | `GET /follow-ups/{id}` | the same | Text is hidden if it names a record that moved to another team | T1, T3, T10 |
| Queue | `GET /queue` | `GET /queue` | Another team's items are left out | T1, T3 |

## Changing

Everyone who may not read the item gets "not found". A team member with the wrong role gets a clear refusal. In both cases, nothing is saved in the work tables.

| Action | Page | API, after `/api/v1` | Who | Special rule | Tests |
|---|---|---|---|---|---|
| Prepare or correct a draft | `POST /requests/{id}/draft` | `POST /requests/{id}/drafts` | Analyst | | T1, T2, T3, T11 |
| Save a note | `POST /packets/{id}/note` | `PATCH /packets/{id}/draft` | Analyst | Only in a draft | T1, T2, T3, T11 |
| Leave out a record, or use it again | `POST /packets/{id}/records` | Part of `drafts` | Analyst | Makes a new draft | T1, T2 |
| Submit | `POST /packets/{id}/submit` | the same | Analyst | Every gap is confirmed | T1, T2, T3, T11 |
| Review or return | `POST /packets/{id}/review` | `POST /packets/{id}/reviews` | Reviewer | **Not someone who submitted any revision** | T1, T2, T3, T5 |
| Prepare a follow-up | `POST /requests/{id}/follow-ups` | the same | Analyst | One open follow-up for each gap | T1, T2, T3, T12 |
| Change its text | `POST /follow-ups/{id}/text` | `PATCH /follow-ups/{id}` | Analyst | The old approval ends | T1, T2, T3, T12 |
| Approve it | `POST /follow-ups/{id}/approve` | the same | Analyst | One exact version | T1, T2, T3, T12 |
| Record it | `POST /follow-ups/{id}/record` | `POST /follow-ups/{id}/enqueue` | Analyst | **The approver must still have access too** | T1, T2, T3, T12, T13 |
| Cancel it | `POST /follow-ups/{id}/cancel` | the same | Analyst | | T1, T2, T3, T12 |

## Open to everyone on this computer

| Address | Why | What it shows |
|---|---|---|
| `GET` and `POST /practice-user` | To choose a practice user | Four invented names |
| `GET /health/live`, `GET /health/ready` | To see if the service works | One word |
| `GET /api/v1/openapi.json` | To describe the API | Addresses and fields, no records |
| `/static` | Styles for the pages | No records |

## Commands

| Command | Who | Note |
|---|---|---|
| `asteria evidence`, `asteria passage` | A practice user with `--as` | The same rules. **A refusal here is not recorded** |
| `asteria refusals` | Anyone who can run commands on this computer | Shows names and kinds of action, no content |
| `asteria setup`, `sync`, `reset` | Anyone who can run commands on this computer | These use the database password from `.env` |

## Actions that nobody may do

| Action | How it is stopped |
|---|---|
| Send a message | There is no code that sends one |
| Approve a claim | There is no such state. A draft with an unknown field is refused |
| Change a submitted revision or an approved text | A database trigger. An administrator can remove it |
| Choose another recipient for a follow-up | The role comes from the gap |

## Tests

| | Test | File |
|---|---|---|
| T1 | `test_sec05_every_page_hides_another_teams_work_and_changes_nothing` | `test_boundaries.py` |
| T2 | `test_sec05_pages_check_the_role_and_not_only_the_buttons` | `test_boundaries.py` |
| T3 | `test_every_protected_route_hides_another_teams_work` | `test_web.py` |
| T4 | `test_sec05_a_download_stops_when_access_is_lost` | `test_boundaries.py` |
| T5 | `test_sec01_...` (three tests) | `test_boundaries.py` |
| T6 | `test_the_request_list_shows_only_the_users_team` | `test_packets.py` |
| T7 | `test_a_permitted_record_can_still_be_refused_as_evidence`, `test_a_restricted_record_is_never_mentioned` | `test_evidence.py` |
| T8 | `test_a_reviewer_does_not_see_work_in_progress` | `test_packets.py` |
| T9 | `test_ac14_export_uses_the_same_checks_as_the_view` | `test_web.py` |
| T10 | `test_text_about_a_record_that_moved_to_another_team_is_hidden` | `test_follow_ups.py` |
| T11 | `test_roles_have_different_actions` | `test_packets.py` |
| T12 | `test_only_an_analyst_may_change_a_follow_up` | `test_follow_ups.py` |
| T13 | `test_sec02_...` (two tests, two people each), `test_act02_lost_permission_records_nothing` | `test_boundaries.py`, `test_follow_ups.py` |

All of them are in `tests/integration`. T1 also checks that Nina can still open every page that the others cannot.
