# 09 · On-prem and air-gapped (worksheet)

*Session: Enterprise Integration · On-Prem and Air-Gapped. A working page. Its last line goes onto pack part 2.*

Some customers will not send data to a hosted model: defence, parts of healthcare and banking, and any site with no outside network at all. The system has to run on their hardware. Almost every layer of the architecture is affected.

## Does this apply to you?

| | |
|---|---|
| May this system ever be deployed on a customer's own hardware, or with no outside network? | yes · no · not decided |
| What decides it (where the data may live, a customer's rule, a contract) | |

If the answer is a firm no, write the reason in one line and stop here. The board may still ask why.

## Hosted, or run it yourself

| Hosted | On-prem or air-gapped |
|---|---|
| The provider runs the model. Capacity grows on demand, new models arrive without work on your side, and you pay per use. Data leaves your network under a contract. | You run the model. Capacity is the hardware in the room. You choose a model you are licensed to run yourself, and every update is a planned delivery. Nothing leaves. |

## What changes

| | The question | Your plan |
|---|---|---|
| **The model** | A model you can run yourself is usually smaller than the best hosted one. Have you run your evaluation set on it? What did it score? | |
| **Capacity** | Fixed. What breaks first now has a hard answer: the hardware. Is it sized for the worst day, and who waits when it is full? | |
| **Updates** | Models, indexes and code arrive by a controlled transfer, sometimes on physical media. Does rollback work without reaching outside? | |
| **Evaluation and tracing** | Both must run inside. No hosted judge, no telemetry sent out. Is the runbook written for the customer's staff? | |
| **Support** | You cannot look at the system when it fails. What can the customer export for you to read, and what must that export leave out? | |

## The calls that would not exist there

Take the list from `02-contracts-at-the-boundaries.md`.

| Outside call today | Exists on the customer's hardware? | What replaces it |
|---|---|---|
| | | |
| | | |

→ Write the summary line at the bottom of `02-contracts-at-the-boundaries.md`.

## What a good entry looks like

A plan that has been measured: "We ran the frozen set on the model we may run ourselves. It scored below the hosted one, and under our bar on these cases. We would not promise the on-prem option until that is fixed." Do not promise anything before you have run your evaluation set on the model you would actually run.

The kit's gate in lab 3 scores answers by comparing known fields, so it uses no judge model. That is the property an air-gapped site needs from an evaluation: it runs inside.

## What the board will press on

- Who waits when the hardware is full?
- How does a fix reach the site, and how do you undo it from outside?
- When it fails and you cannot see it, what do you get to read?
