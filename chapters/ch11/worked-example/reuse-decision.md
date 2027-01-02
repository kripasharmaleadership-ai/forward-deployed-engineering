# Reuse decision: a purchasing team

*Fictional. There is no second customer, and nothing on this page is built. It is a contract on paper.*

A purchasing team checks evidence about suppliers, and a second person reviews it. The pages look the same as ours. They have one different rule: **they may submit only when every document is there.**

- **What might be reused:** the versioned packet. A submitted revision never changes, a correction makes a new revision, and a draft cannot be submitted after its evidence has changed.
- **May we share it?** The code and the invented data have an MIT licence. Nothing from a customer is in it. Work that you did for an employer is another question, and their process decides it.

## Contract

- **It expects:** one request, a list of sources with versions, and a list of gaps
- **It stores:** its own copy of the evidence, who did what, and when
- **It refuses:** an old copy, a repeated action with other content, and a person without the right role
- **It does not do:** approve, pay, send, or decide which documents are needed

## Invented cases

Each case has the same evidence problem. The results must be different.

| Case | Evidence | Asteria | Purchasing |
|---|---|---|---|
| PUR-01 | Everything is there | Submit | Submit |
| PUR-02 | The tax document is missing, and the source was checked | Submit, **after** the analyst confirms the gap | **Refuse**, name the gap, and keep the draft |
| PUR-03 | The source could not be checked | Refuse: we do not know what is missing | Refuse: we do not know what is missing |
| PUR-04 | The document changed after the draft | Refuse, and prepare again | Refuse, and prepare again |
| PUR-05 | Somebody sends a confirmation for the missing document to the API directly | It is accepted if it matches the gap | **Refuse.** The server decides, and not the button |
| PUR-06 | An Asteria analyst searches for PUR-01 | Not found. No list, count, or history shows it | Not found for Asteria's requests either |

PUR-02 and PUR-05 test the changed rule. PUR-03 and PUR-04 test that the rest did not become weaker. PUR-06 tests the separation.

**Result: NOT RUN.** The Asteria column describes rules that have tests today, with other requests. Nobody has built the purchasing column.

## What is Asteria's, and not general

We looked for these places in the code:

| Assumption | Where | For purchasing |
|---|---|---|
| A packet with gaps may be submitted after they are confirmed | `submit`, in `services/packets.py` | Wrong |
| The two required records are an intake record and a service confirmation | `REQUIRED`, in `domain/evidence.py` | Wrong |
| The **service date** selects the policy | `domain/policy.py` | Unknown. Is it the order date, or the contract date? |
| The roles are analyst and reviewer | The permission checks | Perhaps. May the buyer also review? |
| Teams share one database, and a team filter separates them | Every query | Ask the security owner. Two workflows may need two databases |
| The source gives a number to each version, and never changes one | `adapters/source.py` | Unknown |

So "add a setting for partial packets" would correct one row of six.

## Options

| Option | Helps | Costs | Who maintains it |
|---|---|---|---|
| Shared package | One correction helps both teams | Versions, compatibility, and every change is tested twice | **Nobody yet** |
| Starter template: a copy of this repository | Purchasing starts quickly, and can change everything | Our later corrections do not reach them | The purchasing team |
| **Documented pattern:** the contract and the cases on this page | The questions come before the code | They build more themselves | The purchasing team |

**Recommendation: the documented pattern, for now.** We know one real difference and three unknown ones. A shared package also needs an owner, and we do not have one for the first application.

**We would change our mind if** the purchasing team answers the unknown rows, both teams pass all six cases, and somebody accepts the maintenance of a shared part.

## Be careful with these

- **The follow-up queue.** An approval belongs to one exact text, and that idea is useful elsewhere. But our queue sends nothing. If you connect it to real messages and only rename "recorded" to "sent", the old evidence does not apply any more.
- **The evaluation cases.** They show our rules. Copy the method, and write new expected results.

## A report for the product team

| Field | Text |
|---|---|
| Title | A reviewer cannot tell "in preparation" from "not started" |
| Not the title | "Add a reviewer dashboard" |
| Seen | At commit `1879120`, a draft is invisible in the reviewer's list. See [F1](../../ch10/worked-example/friction-log.md#f1-the-reviewer-cannot-see-that-work-has-started) |
| Said by users | Nothing. Nobody has been asked |
| Must stay protected | The content of a draft |
| Missing | Does any reviewer need it, or does the manager? Does it cause double entry? |
| Possible answers | A shared feature, a local setting, a better explanation, or no change |
| Decision | Open |
