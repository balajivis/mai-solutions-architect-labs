# 01 · The layer map

*Pack part 1. Session: Architecture for Scale, Cost and Reliability. Everyone on the board reads this.*

The reference architecture is the same eight layers you listed in the pre-work. Now turn each line into a decision with a reason. A layer may be left out, but say so and say why.

| Layer | The board's question | Your decision | The reason |
|---|---|---|---|
| Interface | How does a person see what the system did, and correct it? | | |
| Graph | Who decides the next step, and what stops a loop? | | |
| Integrations | What can it call, with which credential, and what is the worst call it can reach? | | |
| Knowledge | What does it answer from, who may see each source, and how does a stale document get removed? | | |
| Memory | What does it keep, for whom, and how is a wrong memory corrected? | | |
| Human in the loop | Which actions wait for a person, and how long can that queue get? | | |
| Evaluation | Which fixed set of cases must pass before a change ships? | | |
| Observability | Can you replay one bad run from start to finish, and who is told when quality drops? | | |

## What a good entry looks like

A decision, then the reason. For a layer left out:

> No memory. Each claim is handled alone, and nothing learned on one may leak into another.

A line that only names a product ("Memory: a vector store") is a diagram label, not a decision. If a choice on this page would be expensive to reverse, it also gets a decision record in `10-decision-records.md`.

## What the board will press on

- **One hostile question per layer.** The list is in `review-board/01-board-questions.md`. Write yours for your own system before the board does.
- **"None" will be tested.** If your map says a layer is left out, expect the questioning to go there first. "We have no memory, on purpose" is a strong answer when you can say what the purpose is.
- **Defaults.** A layer you did not design still exists. It runs on its default, and the default for approvals, evaluation and tracing is nothing at all.
