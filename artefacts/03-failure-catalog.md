# 03 · The failure catalog

*Pack part 3. Started in Observability and Evals From Day One. Finished in Platform and Reliability Trade-offs. Operations reads this. It is the document the board spends longest on.*

## Step 1: one row for each component

A component is one of your eight layers, or one outside system it depends on.

| # | The component | How it fails (down · slow · wrong) | How you would know (the signal · the level that raises it · the person who is told) | How far it spreads (how many records before someone notices) |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

"Wrong" is the failure specific to AI systems, and the easiest to leave out. Give every component a "wrong" row if it can have one.

Rows also come from two other pages:

- every store in `07-compliance-hardening.md` where the honest answer was "we do not know";
- every row in `02-contracts-at-the-boundaries.md` where the last column is blank.

**Mark every row where "how you would know" is blank.** That is a failure you would learn about from a customer. Those are the ones the board will ask about.

## Step 2: rank by damage, not by likelihood

Sort by how much harm is done before someone notices. A rare failure that corrupts every record since the last release outranks a daily one that affects a single user.

## Step 3: the top three, handled and shown

Lead the document with these.

| | Failure 1 | Failure 2 | Failure 3 |
|---|---|---|---|
| The failure | | | |
| The control (a narrower permission · a contract line · a gate · a signal with a named person · a step in the order of retreat) | | | |
| How you caused it on purpose (cut the dependency · send the duplicate · plant the bad document) | | | |
| What happened | | | |
| The evidence (a trace, a log line, a recorded run) | | | |
| Its page in the runbook (06) | | | |

Lab: `python labs/lab_4_failure_drill.py` does this for the kit's copilot and writes evidence rows to `reports/lab4-failure-drills.md`. Use it as the pattern. Your rows must come from your own system.

## Step 4: leave the rest visible

Every other row stays in the catalog marked "accepted", with a reason.

| # | The failure | Accepted because | Who accepted it |
|---|---|---|---|
| | | | |

## What a good entry looks like

A good row names a number. "Retrieval returns a replaced policy. We would know when the overrule rate passes the level we set and the claims lead is told. It could reach every claim answered since the index was rebuilt." A row that says "model may hallucinate, low risk" has no signal, no person and no count.

## What the board will press on

- A risk you left off the list. The board is more worried by that than by one you chose to accept.
- "We plan to." The board trusts a failure it has seen handled.
- The hostile questions for evaluation and observability: *your test set passes and customers are complaining. What is the set missing?* and *pick last Tuesday's worst run. Open it now.*
- The load. The load in this catalog must be the load on your scale page.
