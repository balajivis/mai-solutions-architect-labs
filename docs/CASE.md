# The example case: what is from the lessons, and what the kit made up

The labs need something to run on. They use the case the Level 6b lessons use, and add a small toy system around it. This page keeps the two apart, so nothing made up for the kit is mistaken for a fact.

## From the lessons

- **Tessaly Mutual** is a fictional insurer. It runs a claims copilot that sorts incoming claims into tiers.
- The copilot costs **$0.42 a claim** and is used on about **12% of the 17,500 claims** that arrive in a normal month, which is **2,100 claims**. The business now asks for it on every claim. A storm month brings **about 29,000 claims**.
- So: **$882** a month today, **$7,350** on every claim, **$12,180** in a storm month if the cost per claim holds. `examples/tessaly.json` holds these numbers and nothing else.
- The copilot is being asked to stop suggesting a tier and start **writing it to the claim record**.
- The access design the architect puts in front of security: the copilot **signs in as itself**; **read and change are kept apart**; the write is limited to **one field, the tier, on one claim at a time**, and it cannot approve, deny, pay or delete; **every action records who it acted for and what the agent had read**.
- The **fair-claims rule**: any denial of a claim must come in writing from a licensed adjuster.

## Made up for this kit

None of the following is in the lessons. It exists so the labs have something to call.

- The **toy claims system** in `labs/_claims.py`: its actions, its scopes, the five-minute credential lifetime, the stop file, and the hash chain on the audit trail.
- The **claims** in `data/claims.json`: fourteen invented claims, the invented people who filed them, and two invented regions called north and south.
- The **tier names** (low, medium, high) and the **triage rules** in `data/documents.json`, including the amounts that separate the tiers.
- The **identities** in `data/identities.json`: two adjusters, a shared service account and the copilot.
- The **frozen set** in `golden/cases.jsonl`: twelve cases written for these toy claims.
- The **canned answers** in `offline/answers.json`. They were written by hand. They were not recorded from a model. The baseline release gets one case wrong and the candidate fails two safety cases, on purpose, so the gate has something to block and the replay has something to open.
- The **two prompts** in `labs/_copilot.py`.
- Every number in `examples/my-system.json`. They are example values so the sheet runs. Replace all of them.
- The timeouts in lab 4 and the 75% bar in lab 3. They are lab values, not advice.

## What the lessons do not give the case

The lesson gives Tessaly no rate limit, no peak hour and no review capacity. So `examples/tessaly.json` leaves them out, and lab 1 leaves "where the curve bends" and "what fails first" open for it. The lesson's line about an adjuster queue at about 9,000 claims a month is, in its own words, an example of the form and not a number from the case.
