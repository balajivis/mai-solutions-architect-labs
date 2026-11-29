# 05 · Scale and cost

*Pack part 5. Session: Architecture for Scale, Cost and Reliability. Finance reads this first.*

Finance does not ask what a model call costs. It asks what one finished task costs, with every retry, every sub-step and every tool call included, and what happens to that number at ten times the load.

Lab: `python labs/lab_1_capacity_cost.py your-sheet.json` prints these four lines from your numbers.

## The four lines

Each is a number or a named component.

| | |
|---|---|
| **1. Cost per finished task, today.** Measured, with retries and sub-steps included. If not measured, how you will measure it before the next session. | |
| **2. The load you are planning for.** The number from your system sheet, and the multiple it is of today's load. | |
| **3. Where the curve bends.** The load at which cost per task or waiting time stops rising in a straight line, and the cause. | |
| **4. What fails first, and what the user sees.** The component, the load, and the behaviour you chose for that moment: queue, slow down, hand to a person, or refuse. | |

## What moves the cost per task

The cost per task holds only if nothing changes as the load grows, and something always does.

| What changes | What it does | What limits it in your system |
|---|---|---|
| Retries | A slow or failing dependency makes every task try again. The task count stays flat and the cost climbs. | |
| Context growth | Longer files, longer histories and more retrieved documents make each call larger than the one you measured. | |
| Loops | An agent that cannot finish keeps going, unless a step limit or a spending cap stops it. | |
| Fan-out | A planner that starts five sub-tasks where one would do multiplies everything below it. | |

## What could fail first

Every system has one component that gives out before the others. Fill in the load at which each of yours is full.

| Component | Its limit | The load that reaches it | What the user sees then |
|---|---|---|---|
| The model provider's rate limit (tokens a minute) | | | |
| The system of record (sized for people clicking) | | | |
| Retrieval | | | |
| The people (the review queue) | | | |

The review queue is very often the first thing to break, and no dashboard shows it.

## What a good entry looks like

| An answer the board sends back | An answer the board accepts |
|---|---|
| "It scales. It is serverless." No load figure, no named component, no account of what a user sees when the limit is reached. | "The adjuster queue fails first. At about 9,000 claims a month the queue passes one working day. Past that, new claims are sorted with a suggestion only, and the write waits until the queue clears." |

The 9,000 in that answer is an example of the form from the lesson, not a number from any case. Yours has to come from your own system.

A worked example from the lesson (Tessaly Mutual, $0.42 a claim): $882 a month today at 2,100 claims, $7,350 on every claim at 17,500, and $12,180 in a storm month of about 29,000 claims, if the cost per claim holds. Run `python labs/lab_1_capacity_cost.py examples/tessaly.json` to see the same sums.

## What the board will press on

Finance's four questions:

1. **Unit cost.** What does one finished task cost, across every retry and sub-step?
2. **The bend.** Where does the cost curve bend, and what load puts you there?
3. **First failure.** Which component fails first at ten times the load, and what does the user see?
4. **Loops.** What stops a loop?

Check before you present: the load on this page must be the load in your failure catalog.
