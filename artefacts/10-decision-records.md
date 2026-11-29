# 10 · Decision records (worksheet)

*Session: Platform and Reliability Trade-offs. A working page that travels with the pack.*

The board reads decisions, not diagrams. A diagram shows what you built. It does not show what you chose not to build, and that is what a review board wants to hear.

A decision record is four lines. Write one for each choice that would be expensive to reverse.

## The record

Copy this block once per decision.

| | |
|---|---|
| **The decision.** One sentence, stated as a choice already made. | |
| **What you rejected.** The real alternatives, at least one of which a reasonable person would have picked. | |
| **Why.** The constraint that settled it: a cost, a deadline, a rule, a skill your team does or does not have. | |
| **What would change your mind.** The fact that, if it became true, would reopen the question. | |

## Five choices that are hard to reverse

For each one that applies to your system, write the record.

| The choice | What the lesson says about it | Record written? |
|---|---|---|
| One model, or several | A single strong model is simple to operate and evaluate. Routing easy tasks to a cheaper model lowers cost and adds a component that can route wrongly. | |
| Hosted, or run it yourself | Often set by where the data may live, not by preference. See `09-on-prem-and-air-gapped.md`. | |
| Build, or buy (retrieval, orchestration, evaluation, tracing) | A bought platform is faster today and harder to leave. Say what leaving would cost. | |
| While the user waits, or in the background | Answering in the moment needs speed and limits what the agent can do. Background work needs a queue, a status and a way to resume. | |
| One region, or more | More regions survive an outage and multiply the residency and consistency questions. | |

## Reliability is a choice

Say what you promise in numbers, and decide in advance what the system gives up when it cannot keep all of it. A system that answers quickly and wrongly is up and failing.

| | |
|---|---|
| **The promise: speed** | |
| **The promise: the share of tasks that finish** | |
| **The promise: quality on live samples** | |
| Who agreed these three numbers with you | |
| **The order of retreat.** When the model is slow or a dependency is down, what goes first? A common order: stop the optional steps, fall back to suggestion without action, hand the task to a person, then refuse clearly. | 1. 2. 3. 4. |
| **The stop.** One switch that halts the agent's ability to change anything, usable by the person on call without a deploy. | |
| **Rollback.** For a model version, a prompt and an index, each separately. Tried? | |

The stop and rollback lines are copied into `06-runbook.md`.

## Then finish two pack documents

- `03-failure-catalog.md`: rank the rows by damage, handle the top three and show each one working, mark the rest "accepted" with a reason.
- `06-runbook.md`: one page per top failure, then give it to your pair to follow cold.

## What a good entry looks like

| A record the board questions | A record the board accepts |
|---|---|
| "We chose the best platform." No alternative named, no constraint given, and nothing that would change the decision. | "One model, no routing, for now." Rejected: routing by task difficulty. Why: at today's volume the saving is smaller than the cost of a wrong route. Reopen when volume passes the planned load. |

## What the board will press on

- The alternative you did not name.
- The fourth line. It shows the board you chose instead of drifting.
- Whether you hold the decision under pressure. Change your mind only when you are given the fact your own record said would change it.
