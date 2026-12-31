# Data register: Arjun's version

*The records are invented. The copies are real: this is where the application puts data today.*

**No owner and no period is decided.** We did not write a guess, because a guess can look like a rule. The privacy, legal, and records owners of a real customer must decide.

| Copy | What is in it | Why we keep it | Who can read it | Owner | Keep for | Can we delete it today? |
|---|---|---|---|---|---|---|
| Requests, people, and teams | IDs, dates, roles | To check access and choose a policy | Requests: the team. People: no page | Not decided | Not decided | Only everything at once |
| Copied source documents | Full text of every version | To show an exact quote | Analysts and reviewers in the team | Not decided | Not decided | Only everything at once |
| Packet revisions | A second copy of the used text, notes, and gaps | To show what the reviewer saw | The team. Reviewers do not see drafts | Not decided | Not decided | Only everything at once. A trigger refuses changes after submission |
| Reviews | The result and the reason | To explain a return | The team | Not decided | Not decided | Only everything at once |
| Follow-ups and queue | The wording, approval, and a code for the evidence | To show what was approved | The team | Not decided | Not decided | Only everything at once |
| History of actions | Who, what, when, revision, follow-up, version | To explain an action | The team | Not decided | Not decided | Only everything at once |
| Refused attempts | Who, what kind of action, when, a reference | To notice a problem with access | Anyone who can run commands on this computer | Not decided | Not decided | Only everything at once. **The list grows without a limit** |
| Results of repeated actions | IDs, states, and a code for the content | To give a retry the same answer | No page | Not decided | Not decided | Only everything at once |
| **Downloads** (HTML and JSON) | A full packet | So that a person can work with a copy | **Anyone who has the file** | Not decided | Not decided | **No.** We do not know where the file is |
| Application log | An error type, a place in the code, a reference | To find a fault | Whoever sees the terminal. The application does not save it to a file | Not decided | Not decided | Close the terminal, unless you saved it |
| Database log | Database errors. **It can include a full refused row** | PostgreSQL writes it | The database administrator | Not decided | Not decided | Outside the application |
| Backups | None exist | *Proposed for Chapter 9* | | Not decided | Not decided | Not built |

"Everything at once" means `asteria reset`, which empties the practice database. It is a tool for practice. It is not a way to delete one person's data, and it does not reach downloads or logs.

## Text that people type

| Where | Could it contain private details? | What reduces the risk? |
|---|---|---|
| Analyst's note | Yes | A length limit. A reviewer reads it |
| Reason for a return, or for leaving out a record | Yes | A length limit |
| Follow-up | Yes | 600 characters, a page that asks for the least information, and an approval of the exact text |

None of these is checked for private details. That matters most for the follow-up, because one day it may leave the computer.

## Copies that leave our control

| Copy | What happens when access is removed? |
|---|---|
| A download | A new download is refused. **A file that somebody already has stays readable** |
| A page that is already open | It stays on the screen. The next action is refused |
| A follow-up that was already recorded | It stays in the team's queue. The person who lost access can no longer open it |
