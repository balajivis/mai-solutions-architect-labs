# Review board · the questions

*Session: Architecture Review Board. For the panel playing the board, and for the presenter to rehearse against.*

A review board is not a surprise. The same twelve questions come up for almost every AI system, then one deliberately hostile question for each layer. The lessons give no minute-by-minute format for the session, so this sheet gives none either.

## Three readers

Each reviewer reads their own part of the pack first.

| Reviewer | Their question | Reads first |
|---|---|---|
| Security | What can it touch, and as whom? | Part 2 (contracts) and part 4 (tenancy and access) |
| Finance | What does ten times the load cost? | Part 5 (scale and cost) |
| Operations | How will you know it is wrong? | Part 3 (the failure catalog) and part 6 (the runbook) |
| Everyone | | Part 1 (the layer map) |

## The twelve questions

For each: was there a one-sentence answer, and which page of the pack supports it?

### Security

| | Question | Answer given | Evidence shown, or "we plan to"? |
|---|---|---|---|
| 1 | **Identity.** Does the agent have its own identity, or borrow a person's or a shared account? | | |
| 2 | **Read and change.** Which permissions read and which change, and can one credential do both? | | |
| 3 | **The worst call.** What is the most destructive call it can reach, and what stands in front of it besides the prompt? | | |
| 4 | **Attribution.** For any action, can you show who it was for and what the agent had read? | | |

### Finance

| | Question | Answer given | Evidence shown, or "we plan to"? |
|---|---|---|---|
| 5 | **Unit cost.** What does one finished task cost, across every retry and sub-step? | | |
| 6 | **The bend.** Where does the cost curve bend, and what load puts you there? | | |
| 7 | **First failure.** Which component fails first at ten times the load, and what does the user see? | | |
| 8 | **Loops.** What stops a loop? | | |

### Operations

| | Question | Answer given | Evidence shown, or "we plan to"? |
|---|---|---|---|
| 9 | **The gate.** Which evaluation set was frozen before launch, and what is blocked until it passes? | | |
| 10 | **Replay.** Can you replay one bad run from trigger to outcome using the trace alone? | | |
| 11 | **The page.** Who is told, on what signal, and has someone else followed the runbook cold? | | |
| 12 | **Rollback.** What does rollback mean for a model, a prompt and an index, and has it been done once? | | |

## One hostile question for every layer

These are the kind to expect. Rewrite each one for the system in front of you. If the layer map says a layer is left out, go there first.

| Layer | The kind of question | Yours, for this system | How the answer held up |
|---|---|---|---|
| Interface | A user accepts a wrong answer because it looked confident. What on the screen should have warned them? | | |
| Graph | Show me the run where the agent went round in circles. What stopped it, and what had it cost by then? | | |
| Integrations | Your agent's credential is stolen tonight. What can the thief do before you notice? | | |
| Knowledge | A policy was replaced last month and the old one is still in the index. How long until an answer cites it? | | |
| Memory | The agent remembered something false about a customer. Who can see it, and how is it removed? | | |
| Human in the loop | Your approver cleared two hundred items in an hour yesterday. Was that review? | | |
| Evaluation | Your test set passes and customers are complaining. What is the set missing? | | |
| Observability | Pick last Tuesday's worst run. Open it now. | | |

## How answers are judged

The board weighs how the presenter thinks under challenge as heavily as the architecture itself. It is deciding whether to trust them with the next incident.

| An answer that loses the room | An answer that holds |
|---|---|
| "That can't happen." Defending the design as finished. The board now doubts every other page, because it knows something always happens. | "It can. Here is how far it gets." Name the control, show the evidence, and say plainly what is still exposed and whether you chose to accept it. |

Four things to listen for:

- **Answer the question asked.** One sentence first, then the page that supports it.
- **Point at evidence.** A demonstrated failure, a trace, a measured number. "We plan to" is the weakest phrase there is.
- **Say what you do not know.** And how you would find out. A gap the presenter names is a condition. A gap the board finds is a reason to send them back.
- **Hold your decisions.** If an alternative was rejected for a reason, the reason is given again. A mind changes only when it is given the fact its own record said would change it.

## Where two documents disagree

Boards find these. Look for them.

- The load on the scale page against the load in the failure catalog.
- Each outside call in the contracts against the identities on the access page.
