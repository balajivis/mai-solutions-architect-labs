# 02 · Contracts at the boundaries

*Pack part 2. Session: Enterprise Integration · On-Prem and Air-Gapped. The Compliance Hardening session adds the outside parties. Security reads this.*

Most failures happen where two systems meet. A contract is a short written statement of what you send, what you get back, and what each side does when something goes wrong.

Lab: `python labs/lab_4_failure_drill.py` runs one contract through a missed call, a dependency that stays down, a duplicate and an invalid request.

## First, the list

List every call that leaves your system: the model, each tool, each database you do not own, each outside service. Most teams find two or three they had forgotten.

## One row for each boundary

| The call (what it is · who owns the other side · reads or changes) | Schema and timeout (what is accepted · how long you wait) | Retry and idempotency (how often you try again · what makes a repeat safe) | When it stays down (what your system does · what the user sees) |
|---|---|---|---|
| The model | | | |
| | | | |
| | | | |
| | | | |

The four lines, as the lesson gives them:

- **Schema.** The exact shape of what you send and what you accept back. Anything that does not match is rejected at the boundary. This matters most for what the model itself produces.
- **Timeout.** How long you wait before giving up. Without one, a slow dependency holds every task open.
- **Retry.** How many times, how far apart, and for which errors. Retrying a request that failed because it was invalid only multiplies the cost.
- **Idempotency.** What happens if the same request arrives twice. Give every action that changes something a unique key, so the receiving system can recognise a repeat and do nothing.

**Every row where the last column is blank goes into your failure catalog (03).**

## The system of record

It was sized for people clicking at human speed. Three things change when an agent becomes one of its users.

| | Your answer |
|---|---|
| **Rate.** The limit agreed with the owners of that system, and where you enforce it on your side | |
| **The official door.** The supported interface you use (not the screen a person uses) | |
| **Who owns the truth.** Which of your stores are copies that can be rebuilt (index, memory) | |
| How the owners can switch you off | |
| When you showed them this page | |

The team that runs the system of record can refuse your integration. They are reviewers too.

## Outside parties that receive data (from Compliance Hardening)

| Party | What data it receives | Region | What it keeps, and for how long | Set by which contract |
|---|---|---|---|---|
| The model provider | | | | |
| | | | | |

## If it may ever run on a customer's own hardware

Which of the calls above would not exist there, and what replaces each. Work it out in `09-on-prem-and-air-gapped.md` and write the one line here:

## What a good entry looks like

A row is good when a stranger could build the behaviour from it. For the lessons' case, a tier write might read: *accepts a claim id and one of the known tiers, waits a stated number of seconds, retries only when there was no answer, carries the run id as its key, and when the claims system stays down the adjuster sees a suggestion and the write waits.* The lab prints such a row with lab values in it.

A row that says "REST, standard retries" has no schema, no number and nothing for the user.

## What the board will press on

- A call you forgot to list. Compare this page with the access page: every outside call must appear there with an identity.
- A blank last column. What does the user see when that dependency stays down?
- The same request arriving twice. Which changes carry a key?
- *Your agent's credential is stolen tonight. What can the thief do before you notice?*
