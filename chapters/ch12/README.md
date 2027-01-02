# Chapter 12: Your Next Engagement

*Demonstrate Your Readiness*

Arjun writes: "Delivered an AI platform that transformed healthcare operations." Nina asks where we measured that. In this exercise you describe your work so that somebody can check it, practise difficult conversations, and plan the first 90 days of your next engagement.

**You need:** Chapter 12 and a text editor for Part A, which takes about two hours. Part B takes about an hour, and is better with a partner. Running the application is optional. You do not need a cloud account or an AI account.

**You will practise:** reading a role for the work behind it, connecting each claim to evidence, and saying what you have not done.

> [!IMPORTANT]
> The application in this repository is a **local learning project with invented records**. It has no users, no AI model, and no production deployment. The project belongs to its authors. Claim only what **you** read, ran, changed, or observed, and give credit for the rest.

## Part A: Prepare your evidence

Copy the [templates](templates/) folder to a **private** place. Your role notes and your private work do not belong in a public repository.

| Step | Question to answer | Template | Arjun's version |
|---|---|---|---|
| 1 | What work does this role really expect? | [Role expectations](templates/role-expectations.md) | [Role expectations](worked-example/role-expectations.md) |
| 2 | What can you show today, and what comes next? | [Learning route](templates/learning-route.md) | Yours only. Start with the [small tasks](#small-tasks-to-start-with) |
| 3 | Which evidence supports each claim? | [Evidence register](templates/evidence-register.md) | [Evidence register](worked-example/evidence-register.md) |
| 4 | How do you explain the project in two minutes? | [Portfolio case study](templates/portfolio-case-study.md) | [Case study](worked-example/portfolio-case-study.md) |
| 5 | Is every sentence true, and may you share it? | [Claim review](templates/claim-review.md) | [Claim review](worked-example/claim-review.md) |
| 6 | What happens in the first 90 days, and what if you are blocked? | [First engagement plan](templates/first-engagement-plan.md) | [First engagement plan](worked-example/first-engagement-plan.md) |

## Part B: Practise

### 1. Practise aloud

Use the [interview practice](templates/interview-practice.md). It has four prompts. Give your partner the [partner sheet](interview-partner-sheet.md), which has a second fact for each prompt. Do not read it yourself.

These prompts were written for this book. No employer uses them, as far as we know. If you practise alone, write **self-practice** in the record, and leave the feedback empty.

### 2. Follow one claim

Choose one row of the [evidence register](worked-example/evidence-register.md). Open the source, and try to prove the row wrong. Is the version right? Does the evidence show as much as the claim says?

### 3. Reproduce one result yourself

This needs the [Chapter 4 setup](../ch04/README.md#set-it-up):

```bash
python evaluations/run.py --name my-run
```

It uses a temporary database, so your practice packets are safe. Write your own date, commit, and computer in your register. Now you may say "I reproduced it". Before, you could only say "the project reports it".

### 4. Ask someone to read it

Give your case study to another person for five minutes. Then ask the questions in [Check your work](#check-your-work).

## Small tasks to start with

Choose one. Each ends with something that you can show.

| You want to practise | Task | You can show |
|---|---|---|
| Programming | Change a [fixture](../../sample-data/documents.json) in your copy, predict the result, and run the tests | Your prediction, the result, and the difference |
| Pages | Read a page with the keyboard only, and write down where you get lost | One finding, with the steps |
| API and access | Find out why a hidden button is not protection, in [Chapter 8](../ch08/README.md) | A permitted and a refused request |
| Databases | Explain what happens when two people change one packet, in [Chapter 5](../ch05/README.md) | The conflict, and why nothing is lost |
| Testing | Break one rule on purpose, and see if a test notices | The rule, the test, or a missing test |
| Operations | Do the [Chapter 9 rehearsal](../ch09/README.md), or be the maintainer in [Chapter 11](../ch11/README.md) | Your record, **with the hints** |
| Discovery | Ask someone to show you a task that became difficult. Do not propose anything | What you saw, and what you assumed wrongly |
| AI evaluation | Write [held-out cases](../../evaluations/README.md#add-held-out-cases) from the requirements | The cases, and the reasons for the expected results |

If you find a mistake, [open an issue](https://github.com/kripasharmaleadership-ai/forward-deployed-engineering/issues) with invented data. A small correction with good evidence is real experience.

## Check your work

Ask your reader:

1. What did this person do, and what did they only read?
2. Which limit do you remember?
3. Choose one claim. Could you check it?
4. What would this person practise next?

If they say "they built a healthcare AI platform", write the first paragraph again. Finish with [Test your judgement](test-your-judgement.md).

This is a review of your text. It does not prove that you are ready for every part of an FDE role, and reading this book does not prove it either.

## Before you share

- [ ] No customer, employer, or personal information, also not in pictures and file history
- [ ] Permission to share, for all work that is not only yours
- [ ] Credit for this project, its licence, and every important use of an AI assistant
- [ ] Every number has a unit, a scope, and a source
- [ ] What is missing says NOT RUN

## The end of the book

The book ends, and the work does not. Nobody has run the [adoption trial](../ch10/worked-example/outcome-review.md) or the [maintainer exercise](../ch11/worked-example/maintainer-exercise.md). The backup contact still has no name. If you do one of them, you will have evidence that this project does not have yet.

Arjun starts the next engagement with one question. You can use it too: "Can you show me the last time this task became difficult?"
