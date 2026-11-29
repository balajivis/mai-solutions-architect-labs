# 11 · The Solutions Architecture

*Session: Architecture Review Board. The cover page of the pack you present and defend.*

The Solutions Architecture is the pack you have written across the weekend: six short documents for one system. This page assembles them. It adds no new content.

| | |
|---|---|
| The system | |
| What a finished task is | |
| Author | |
| Pair (followed the runbook cold) | |
| Cross-fork reviewer (Level 6a) | |

## The pack

| Part | Document | Who reads it first | Done? |
|---|---|---|---|
| 1 | [The layer map](01-layer-map.md): one line for each of the eight layers, including the ones that say "none" | Everyone | |
| 2 | [Contracts at the boundaries](02-contracts-at-the-boundaries.md): what each outside call takes, returns and promises | Security | |
| 3 | [The failure catalog](03-failure-catalog.md): what can go wrong, how you would know, how far it spreads, and the top three handled | Operations | |
| 4 | [Tenancy and access](04-tenancy-and-access.md): who and what can read or change, and under whose identity | Security | |
| 5 | [Scale and cost](05-scale-and-cost.md): cost per finished task at the planned load, where the curve bends, and what fails first | Finance | |
| 6 | [The runbook](06-runbook.md): who is told, the steps they follow, and how to roll back | Operations | |

Working pages that travel with it: the [system sheet](00-system-sheet.md), [compliance hardening](07-compliance-hardening.md), the [observability and eval plan](08-observability-and-eval-plan.md), [on-prem and air-gapped](09-on-prem-and-air-gapped.md) and the [decision records](10-decision-records.md).

## Before you present: check the pack against itself

Boards find the places where two documents disagree.

- [ ] The load on the scale page (5) is the load in the failure catalog (3).
- [ ] Every outside call in the contracts (2) appears in the access page (4) with an identity.
- [ ] Every contract row with a blank last column is a row in the failure catalog.
- [ ] Every store where the answer was "we do not know" is a row in the failure catalog.
- [ ] Each of the top three failures has a page in the runbook.
- [ ] Someone other than you has followed one runbook page cold, and you can name them.

## One sentence for each of the twelve questions

Have a one-sentence answer to each, with the page of the pack that supports it.

| Reviewer | Question | Your one sentence | Page |
|---|---|---|---|
| Security | **Identity.** Does the agent have its own identity, or borrow a person's or a shared account? | | 4 |
| Security | **Read and change.** Which permissions read and which change, and can one credential do both? | | 4 |
| Security | **The worst call.** What is the most destructive call it can reach, and what stands in front of it besides the prompt? | | 4 |
| Security | **Attribution.** For any action, can you show who it was for and what the agent had read? | | 4 |
| Finance | **Unit cost.** What does one finished task cost, across every retry and sub-step? | | 5 |
| Finance | **The bend.** Where does the cost curve bend, and what load puts you there? | | 5 |
| Finance | **First failure.** Which component fails first at ten times the load, and what does the user see? | | 5 |
| Finance | **Loops.** What stops a loop? | | 1, 5 |
| Operations | **The gate.** Which evaluation set was frozen before launch, and what is blocked until it passes? | | 3, with worksheet 08 |
| Operations | **Replay.** Can you replay one bad run from trigger to outcome using the trace alone? | | 3, with worksheet 08 |
| Operations | **The page.** Who is told, on what signal, and has someone else followed the runbook cold? | | 6 |
| Operations | **Rollback.** What does rollback mean for a model, a prompt and an index, and has it been done once? | | 6 |

The hostile question for each layer, and how answers are judged, are in [`review-board/01-board-questions.md`](../review-board/01-board-questions.md).

## What you do not know yet

A gap you name is a condition. A gap the board finds is a reason to send you back.

| The gap | How you would find out |
|---|---|
| | |

## After the board

Write the conditions down as they are given, on [`review-board/03-sign-off.md`](../review-board/03-sign-off.md). Then take the pack to the real reviewers at work. Start with the one whose question you answered worst.
