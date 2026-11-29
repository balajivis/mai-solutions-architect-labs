# 00 · System sheet (pre-work)

*Session: Pre-Work · Choose the System. One hour, before the first session. Every session of the weekend works on this page.*

Do not draft the documents yet. Bring facts. An honest page of numbers and names now saves you from inventing them in front of the board.

## The system

| | |
|---|---|
| Name (disguise the company if you need to) | |
| Whose is it? (your Level 5 product, or a system you own or work beside) | |
| Does it call tools or write to another system? Which? | |
| Users today, and users planned | |

Pick a system you can answer for. The board will ask what happens at ten times the load, who can delete what, and how you would know the system was wrong. Choose one where you can find those answers, or can honestly say nobody has them yet.

## Four facts

Write a few lines under each. The whole thing should fit on one page.

**1. What it does, and what a finished task is**

- The job, in one sentence:
- What "done" means (a claim sorted, a ticket closed, a report sent):

**2. Its load** (finished tasks; write "never measured" if nobody has counted)

| On a normal day | On the worst day you have seen | The number you are asked to plan for |
|---|---|---|
| | | |

**3. Its data constraints**

| Kind of data it reads or writes | How sensitive | Where it may live | How long it may be kept |
|---|---|---|---|
| | | | |
| | | | |

Any rule that says a person must make the final decision:

**4. Who has to approve it** (names, or at least roles: the people who can say no)

| Security | Finance | Operations | Compliance or legal, if your industry has them in the room |
|---|---|---|---|
| | | | |

## First layer map

One line per layer, for the system as it is today. A layer you did not design still exists. It runs on its default.

| Layer | What to write | Your line ("none" is an answer) |
|---|---|---|
| Interface | Where a person or another system meets it | |
| Graph | What decides the next step: fixed code, a model, or a mix | |
| Integrations | Every outside system it can call, and with which credential | |
| Knowledge | The documents and data it answers from, and how they stay current | |
| Memory | What it keeps between tasks, and for whom | |
| Human in the loop | Which actions wait for a person, and who that person is | |
| Evaluation | The fixed set of cases it must pass before a change ships | |
| Observability | What is recorded about each run, and who looks at it | |

If a layer has nothing in it, write "none". It is usually the most useful line on the page, because it tells you where the weekend's work is.

## What a good entry looks like

| A weak entry | A usable entry |
|---|---|
| Load: high. Data: sensitive. Approvers: the usual. | 2,100 claims a month, 17,500 asked for. Reads the claim file and the policy. Writes one field. Health details never leave the region. Security, finance and claims operations each sign. |

The usable entry is the lessons' case, Tessaly Mutual. Nobody reading the weak one can say how many tasks a day, which fields are sensitive, or who signs.

## Confidentiality

Bring only what your employer would let you say in a classroom. Leave credentials, customer data, contracts and internal diagrams at work. Rename the company and its people. Keep the numbers and the constraints true.

## Ready check

- [ ] One system named
- [ ] What a finished task is
- [ ] Tasks on a normal day, the worst day, and the day you must plan for
- [ ] The data it touches and where that data may live
- [ ] The people who can say no
- [ ] One line per layer, with "none" where it is true

Three ideas from Level 4 are used and not taught again: cost per task (*Cost Dynamics*), the frozen test set (*Production Evals*) and the security review (*Hardening for the Enterprise Review*). Reread any that is rusty.
