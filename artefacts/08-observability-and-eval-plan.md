# 08 · Observability and eval plan (worksheet)

*Session: Observability and Evals From Day One. A working page. It feeds pack parts 3 and 6.*

Operations' question: how will you know it is wrong? An AI system fails quietly. It returns a confident answer that is wrong, the status page stays green, and the first person to notice is a customer. The answer cannot be added after launch, because it needs things the system must have recorded from the first day.

Lab: `python labs/lab_3_trace_and_gate.py --dry` shows the gate, the replay and the signals on the kit's claims copilot.

## The four things operations wants to see

| | Have it today? |
|---|---|
| A frozen evaluation set: real cases with the answers you would accept, fixed before launch | |
| One bad run, replayed from trigger to outcome, using the trace alone | |
| A signal, and a person: who is told, on what signal, before a customer notices | |
| A runbook, followed cold by someone who did not write it, rollback included | |

## 1. The gate

Freeze the measure before the system is good. Cases written afterwards only describe what you already built.

| | |
|---|---|
| Where the set lives, and how many cases | |
| When it was frozen, and how you would know if it moved (a hash, a locked file) | |
| The named person who owns the set | |
| What runs it: every change to the model, the prompt or the index? | |
| The bar a release must reach | |
| The safety cases: every case where the agent must stop and ask a person has to pass, every time. How many do you have? | |
| What is blocked when it fails (the deploy itself, or only a report?) | |

| Evaluation as a report | Evaluation as a gate |
|---|---|
| The number is in a notebook. A release goes out because the demo looked fine, and the score is checked the week after. | The pipeline runs the set on every change to the model, the prompt or the index. A failing run stops the deploy, and a named person owns the set. |

## 2. The trace

A customer says the system got their case wrong last week. Can you open that one run and see every step, without rerunning it and without asking the engineer who built it?

| The trace records | Recorded today? |
|---|---|
| **The trigger.** What started the run, and for whom | |
| **Every retrieval.** What was searched for, and which documents came back, with versions | |
| **Every model call.** The prompt, the response, the model version, the tokens and the time taken | |
| **Every tool call.** Inputs, result, how long it took, and whether it was retried | |
| **The outcome.** What was written, who approved it if anyone did, and what the run cost | |

| | |
|---|---|
| The one identifier that ties a run together, across every agent and service | |
| Who may read traces | |
| How long traces are kept | |
| Which fields are masked | |

A full trace contains whatever was in the prompt. This is the retention question from Compliance Hardening, applied to your own logs.

## 3. The signals

A dashboard nobody watches is not monitoring. For each way your system can go wrong: the number that moves first, the level at which someone is told, and who that someone is.

| Signal | Your number today | The level that tells someone | Who is told |
|---|---|---|---|
| **Quality.** A sample of live runs scored against the same standard as the evaluation set | | | |
| **How often people overrule it.** The share of the agent's answers a person changes | | | |
| **Cost per finished task.** A sudden rise means retries, loops or larger inputs | | | |
| **Waiting.** Response time at the median and at the slow end, and the length of the human review queue | | | |
| **Refusals and escalations.** Both too many and too few are signals | | | |

## 4. Start the failure catalog

Go to `03-failure-catalog.md` and write one row for each component: how it fails, how you would know, how far it spreads. The signals above are the "how you would know" column.

## What a good entry looks like

Every row of the signals table has a number, a level and a name. "The on-call team" is not a name. A gate entry says what is blocked, not what is reported.

## What the board will press on

Operations' four questions:

1. **The gate.** Which evaluation set was frozen before launch, and what is blocked until it passes?
2. **Replay.** Can you replay one bad run from trigger to outcome using the trace alone?
3. **The page.** Who is told, on what signal, and has someone else followed the runbook cold?
4. **Rollback.** What does rollback mean for a model, a prompt and an index, and has it been done once?

And the hostile ones: *your test set passes and customers are complaining. What is the set missing?* and *pick last Tuesday's worst run. Open it now.*
