# Book context and story continuity

## Reader and promise

Author: Kripa Shankar Sharma. Title: The Forward Deployed Engineer. Subtitle: Bridging the Gap — Problem Solving at the Edge of Execution.

The book uses simple English for engineers entering FDE roles and nontechnical readers learning the responsibilities. It follows a continuous fictional engagement. The project turns its lessons into inspectable artefacts rather than promising production readiness.

## Characters and setting

- **Asteria Healthcare is fictional.** It is not the author's employer or a real client.
- **Nina is fictional.** She is an operations analyst who gathers and checks evidence for a reviewer. She understands the workflow and corrects Arjun's assumptions.
- **Arjun is fictional.** He is the forward deployed engineer. He investigates, builds, tests, communicates, and helps transfer ownership. He does not hold policy, legal, clinical, or claims decision authority.
- Other roles: reviewer, policy owner, data owner, sponsor, operator/security specialist. Do not make Arjun the approver for every role.

## Current story checkpoint

Chapter 1 introduces responsibilities and ends with a missing-policy-date problem. Chapter 2 opens on Wednesday. Arjun suggests making the field required. Nina asks which date. Received date, service date, and policy effective date are different. A required field cannot supply missing evidence.

Nina shows routine, returned, and unfinished work. A hidden message-history check prevents duplicate requests. A policy link is insufficient when the reviewer cannot verify why that version applies. An unfinished case needs confirmed evidence, not a model's guess. The team maps ownership, separates effort from waiting, and agrees to scope a bounded evidence-preparation workflow.

Three journeys: prepare a packet with enough evidence; continue visibly when evidence is missing; return and correct a disputed packet. Open questions remain about rules, access, baseline, and acceptance. Later project fixtures make explicit invented decisions to enable a runnable teaching example; do not portray those as already agreed in Chapter 2.

## Lifecycle language

Discovery, Inception, Construction, Operation, Maintenance are the book's editorial teaching framework. They are not a joint industry standard. AWS AI-DLC has its own named phases; other providers offer complementary guidance. Do not claim vendor certification, endorsement, or mandatory adoption.

Deployment preparation spans the lifecycle: constraints and owners in Discovery/Inception; packaging, staging, release and rollback tests in Construction; controlled production deployment and support in Operation; subsequent releases and regression checks in Maintenance. Deployment puts a version in an environment; release makes it available to the intended users. Neither implies every user is enabled immediately.

## Editorial rules

Preserve the approved 12-chapter index. Chapter 1 and Chapter 2 are drafted; later chapters will be written separately. Figures and code examples must match tested behaviour. Synthetic numbers must be labelled as examples. Do not invent measured business savings, real customer testimonials, GitHub addresses, or production usage.

Keep deployment and security responsibilities visible from the start, even though Chapters 8 and 9 deepen them. Use the simplest adequate solution; a deterministic workflow is a valid outcome. Do not force an agent into the project to make it sound advanced.
