# Modern AI Pro · the Solutions Architect kit

The lab kit for **Level 6b, AI Solutions Architect**. This is the production track of Level 6.

Over the weekend you write the production architecture of one real system and defend it before a technical review board. The architecture is a pack of six short documents. Each session writes one or two of them, always for the same system. A peer from Level 6a, the strategy track, sits in as cross-fork reviewer.

This repo holds three things:

- **`artefacts/`** the templates for the six documents, and the working pages that feed them
- **`labs/`** four small labs that let you measure or watch the things the board asks about
- **`review-board/`** the board's questions, the sheet for your Level 6a reviewer, and the sign-off page

The pack is about **your** system. The labs run on a small example so you can see each idea working before you write it down for your own.

## Setup (about ten minutes, before the first session)

Get the kit (clone this repository), then:

```bash
cd mai-solutions-architect-labs
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt                      # three small packages, no local models
cp .env.example .env
```

Paste your practice key into `OPENAI_API_KEY` in `.env`. Your practice key is in your welcome email; replace it on the Practice page at [study.modernaipro.com/practice](https://study.modernaipro.com/practice).

The key only works with the `OPENAI_BASE_URL` already in the file. The key and the address travel together.

Then check the whole chain with one command:

```bash
python labs/lab_0_setup.py             # Python, the kit's files, the offline path, your key
python labs/lab_0_setup.py --offline   # the same without the key check
```

**No key yet?** Every lab runs with `--dry`. It plays canned answers from `offline/answers.json` and makes no network call. Labs 1 and 4 never call a model at all.

## The weekend, in order

| Session | You write | Lab |
|---|---|---|
| **Pre-work · Choose the System** | `00-system-sheet.md`: four facts about your system and a first layer map | `lab_0_setup.py` |
| **Day 1 · Architecture for Scale, Cost and Reliability** | `01-layer-map.md` (pack part 1) and `05-scale-and-cost.md` (pack part 5) | `lab_1_capacity_cost.py` |
| **Day 2 · Agent Identity and Scoped Access** | `04-tenancy-and-access.md` (pack part 4) | `lab_2_scoped_access.py` |
| **Day 2 · Compliance Hardening** | `07-compliance-hardening.md`, then the audit and retention lines on part 4 and the outside parties on part 2 | stage 5 of lab 2 (the audit trail) |
| **Day 2 · Observability and Evals From Day One** | `08-observability-and-eval-plan.md`, then the first half of `03-failure-catalog.md` (pack part 3) | `lab_3_trace_and_gate.py` |
| **Day 3 · Enterprise Integration · On-Prem and Air-Gapped** | `02-contracts-at-the-boundaries.md` (pack part 2) and `09-on-prem-and-air-gapped.md` | `lab_4_failure_drill.py`, stages 1 to 4 |
| **Day 3 · Platform and Reliability Trade-offs** | `10-decision-records.md`, then finish `03-failure-catalog.md` and write `06-runbook.md` (pack part 6) | `lab_4_failure_drill.py`, stage 5 |
| **Day 3 · Architecture Review Board** | `11-solutions-architecture.md`, the cover page that assembles the pack | the `review-board/` pack |

## The pack

The artefact numbers 01 to 06 are the lessons' own part numbers, so "pack part 4" is always `04-…`. That means you do not fill the files in number order. Follow the table above.

| File | Pack part | Who reads it first |
|---|---|---|
| `01-layer-map.md` | 1 · The layer map | Everyone |
| `02-contracts-at-the-boundaries.md` | 2 · Contracts at the boundaries | Security |
| `03-failure-catalog.md` | 3 · The failure catalog | Operations |
| `04-tenancy-and-access.md` | 4 · Tenancy and access | Security |
| `05-scale-and-cost.md` | 5 · Scale and cost | Finance |
| `06-runbook.md` | 6 · The runbook | Operations |

`00` is the pre-work sheet. `07` to `10` are working pages for one session each. `11` is the cover page. Every template ends with what a good entry looks like and what the board will press on.

## The labs

| Lab | What you see | Calls a model? |
|---|---|---|
| `lab_0_setup.py` | Four checks, with the fix printed beside anything that fails | one tiny call, skipped by `--offline` |
| `lab_1_capacity_cost.py` | Cost per finished task, the cost at each load, how full each limit is in the busiest hour, and what fails first. Arithmetic on numbers you enter. | never |
| `lab_2_scoped_access.py` | The same eight calls under three sign-ins. Credentials issued apart, for one claim, for minutes. A claim that tells the assistant to deny and delete. Filter before retrieval. An audit trail you can check. | stage 3 only |
| `lab_3_trace_and_gate.py` | A frozen set and its hash. A gate that passes one release and blocks another. One bad run replayed from the trace alone. The signals, and who is told. | yes, about 24 short calls |
| `lab_4_failure_drill.py` | One boundary under a missed call, a dependency that stays down, a duplicate, an invalid request and the stop switch | never |

```bash
python labs/lab_1_capacity_cost.py examples/tessaly.json      # the lessons' case
python labs/lab_1_capacity_cost.py examples/my-system.json    # copy it, then enter your numbers
python labs/lab_2_scoped_access.py --dry
python labs/lab_3_trace_and_gate.py --dry
python labs/lab_4_failure_drill.py
```

Labs 2, 3 and 4 are walkthroughs. In a terminal, Enter runs a stage, `s` skips it and `q` quits. Each lab writes a short results page to `reports/`, which is yours and is not tracked by git.

Two more commands from lab 3 are worth knowing:

```bash
python labs/lab_3_trace_and_gate.py --gate --release candidate --dry   # exit code 1: the release is blocked
python labs/lab_3_trace_and_gate.py --replay RUN_ID --dry              # one run, from its trace
```

**Prices.** The kit holds none. Prices move. Take today's from your provider's price page and enter them in your own sheet. Until you do, lab 1 prints tokens and limits and leaves the money blank.

**The model.** The labs call the class proxy with the alias in `labs/_kit.py`. The proxy serves one class model and ignores the name it is sent.

## The example the labs run on

The labs use the lessons' case: Tessaly Mutual, a fictional insurer whose claims copilot sorts incoming claims into tiers. The kit adds a toy claims system so there is something to call. [`docs/CASE.md`](docs/CASE.md) says which facts come from the lessons and which were made up for the kit.

## What is in the box

| | |
|---|---|
| `artefacts/` | the twelve templates |
| `review-board/` | the board's questions, the cross-fork review sheet, the sign-off page |
| `labs/_kit.py` | the plumbing: `client()`, a metered and traced `chat()`, the dry client, the walkthrough loop. Open it. |
| `labs/_claims.py` | the toy claims system. Every permission check lives inside it, and every call writes one audit line. |
| `labs/_copilot.py` | the tier copilot: one run from trigger to outcome, with a trace line for each step |
| `data/` | the toy claims, documents and identities |
| `golden/` | the frozen evaluation set (12 cases) and the hash it was frozen at |
| `offline/answers.json` | the canned answers `--dry` plays back. Written by hand, not recorded from a model. |
| `examples/` | lab 1 sheets: the lessons' case, and a template for your system |

## Stuck?

Read [`FAQ.md`](FAQ.md) first. It covers the common errors.
