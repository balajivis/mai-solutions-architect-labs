# 06 · The runbook

*Pack part 6. Session: Platform and Reliability Trade-offs. Operations reads this.*

The runbook is for someone who did not build the system, is half awake, and has to act. For each of your top failures it is one page that starts with what they will see.

Copy the page below once for each of your top three failures.

---

## Page: (name the failure)

**1. What you will see.** The alert, in the words it arrives in.

>

**2. Make it safe first.** The stop switch, and how to confirm it worked.

- The switch:
- How to confirm:

**3. Find out how far it went.** The query or trace view that shows which runs and records were affected.

-

**4. Put it right.** Rollback, step by step, and how to repair the affected records.

- Roll back the model, the prompt or the index (which one, and how):
- Repair the records:

**5. Who to tell.** Names and order, including the owner of any outside system you wrote to.

1.
2.
3.

---

## Rollback, each on its own

A rollback that has never been tried is a hope.

| What | How it is rolled back | Last tried (when, by whom) |
|---|---|---|
| The model version | | |
| The prompt | | |
| The index | | |

## The stop

One switch that halts the agent's ability to change anything, usable by the person on call without a deploy.

| | |
|---|---|
| Where it is | |
| Who may throw it | |
| What still works when it is on | |

The kit's version is one file, checked inside the system of record: see stage 5 of `python labs/lab_4_failure_drill.py`.

## Followed cold

Before the board, give your runbook to your pair and have them follow one page without your help.

| Who followed it | Which page | Where they got stuck | What you changed |
|---|---|---|---|
| | | | |

## What a good entry looks like

Step 1 quotes the alert as it arrives. Step 2 can be done by someone who has never opened the code. Every step is a thing to do, not a thing to understand. If a step says "investigate the issue", it is not a step yet.

## What the board will press on

Operations' questions on this page:

- **The page.** Who is told, on what signal, and has someone else followed the runbook cold?
- **Rollback.** What does rollback mean for a model, a prompt and an index, and has it been done once?
- Who else has followed it? Have the name ready.
