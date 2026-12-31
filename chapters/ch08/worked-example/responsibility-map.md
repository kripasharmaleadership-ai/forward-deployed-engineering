# Responsibility map: Arjun's version

*The people are fictional, so no real person is named here.*

The book uses five phases to teach the work. They are **not** a standard that every company follows. For example, AWS uses three in its AI-Driven Development Life Cycle: Inception, Construction, and Operations.

| Phase | Security work | Who decides (a role) | Named person | FDE brings | Status |
|---|---|---|---|---|---|
| **Discovery** | Find the data, the harm, and the owners | Data owner | Not named | A [data register](data-handling-register.md) | Started. Owners are missing |
| **Inception** | Agree who may do what, and who reviews | Workflow owner, with security | Not named | A [permission matrix](permission-matrix.md) and a [decision log](decision-log.md) | Two rules are decided for this project |
| **Construction** | Build the limits, then try to break them | Workflow owner, for the rules | Not named | [Evidence](security-evidence.md), including what failed | Done for the local mock |
| **Operation** | Watch access, respond, and recover | Service and security owners | Not named | Runbooks | Not started. See Chapter 9 |
| **Maintenance** | Check again after a change, and remove old access | Service owner | Not named | Updated tests and reviews | Not started |

## Decisions that the FDE must not make alone

| Decision | Who should make it |
|---|---|
| Is the remaining risk acceptable? | The release or risk owner |
| Which laws and contracts apply? | Privacy and legal specialists |
| How do people sign in, and how fast is access removed everywhere? | The identity team |
| How long is each copy kept? | The records owner |
| Is the policy version correct? | The policy owner |

An AI assistant wrote much of this code and its tests. It can prepare any file in this pack. It cannot be the reviewer, and it cannot accept a risk.

## When we are not sure who may see something

1. **Stop** that action. Do not use an account with more access to keep the demonstration moving.
2. **Tell** the workflow owner and the security contact what is affected, since when, and what has been stopped.
3. **Send a reference, not the packet.** Every error page shows one.
4. **Agree** who decides next, and by when.
5. **Write** the answer in the [decision log](decision-log.md).
