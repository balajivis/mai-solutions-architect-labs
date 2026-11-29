# 07 · Compliance hardening (worksheet)

*Session: Compliance Hardening. A working page. What you find here goes into pack parts 2, 3 and 4.*

A reviewer wants evidence, not assurance. This page covers the four things nearly every review asks of an AI system. It is general practice and names no regulation. Which rules apply depends on your industry and where you operate, and your compliance team is the one that names them.

## 1. What happened? The audit trail

The test: pick one decision the system made a year ago. Can you show what it was asked, what it read, what it did and who approved it, without relying on anyone's memory?

| The trail must hold | Recorded today? | Where |
|---|---|---|
| **Who.** The agent's own identity, and the person or process it acted for | | |
| **What it read.** The documents and records in front of the model, with their versions | | |
| **What it did.** Each tool call with its inputs and result, and the final outcome | | |
| **Which version.** The model, the prompt and the index in use | | |
| **Who approved.** For any action that waited for a person: who, when, and what they were shown | | |

- [ ] The trail is kept somewhere the agent cannot write to or delete from.
- [ ] Engineers cannot quietly change it.

→ Copy these lines to the audit section of `04-tenancy-and-access.md`.

## 2. Where is the data? 3. How long is it kept, and can you delete it?

An AI system makes more copies than you think. A deletion request, or a rule that data must stay in one region, applies to all of them.

| Store | Region it lives in | How long it is kept | How a deletion reaches it |
|---|---|---|---|
| The source records | | | |
| The index (chunks, and the embeddings made from them) | | | |
| Prompts and traces | | | |
| Memory | | | |
| Evaluation sets (real cases copied into a test set) | | | |
| The model provider (what it keeps, how long, which region, used for training or not) | | | |

"We do not know" is an allowed answer. Each one is a finding for your failure catalog (03), and better found by you than by the reviewer.

→ Note every outside party on `02-contracts-at-the-boundaries.md`.

## 4. Who decided? Decisions a person must make

| The decision | Who is qualified to make it | How the system enforces it (not the prompt) |
|---|---|---|
| | | |

| A rule in the prompt | A rule in the system |
|---|---|
| "Never deny a claim." It holds until an unusual claim, a long conversation or a crafted document leads the model somewhere else. A reviewer will not accept it as a control. | The agent cannot record a denial. The permission does not exist for its identity. The denial screen requires an adjuster's sign-in, and the trail shows whose it was. |

**Approval that means something.** A person who approves two hundred items an hour is not deciding.

| Approver | Items they see | Time they spend on each | How often they change the agent's answer |
|---|---|---|---|
| | | | |

## The evidence folder

List what your folder would hold for your system today, and mark what is missing.

| In the folder | Have it? | Where it comes from |
|---|---|---|
| A data-flow page: every store and every outside party that receives data, with region and retention | | sections 2 and 3 above |
| The access page | | `04-tenancy-and-access.md` |
| A sample from the audit trail: one real decision, reconstructed from start to finish | | |
| Evaluation results: the fixed test set, the last result, and the rule that blocks a release when it fails | | `08-observability-and-eval-plan.md` |
| The decisions a person makes: which ones, who is qualified, and how the system enforces it | | section 4 above |
| The incident procedure: who is told, how fast, and how the system is stopped | | becomes `06-runbook.md` |

## What the board will press on

- One decision, reconstructed. Not a description of the logging: the record itself.
- The copies. Which store did you forget?
- *Your approver cleared two hundred items in an hour yesterday. Was that review?*
