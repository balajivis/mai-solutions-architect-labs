# FAQ · Solutions Architect kit

**I have no key yet. Can I still run the labs?** Yes. Add `--dry` to labs 2 and 3. They play canned answers from `offline/answers.json` and make no network call. Labs 1 and 4 never call a model. `python labs/lab_0_setup.py --offline` checks everything except the key.

**Where is my key?** Your practice key is in your welcome email; replace it on the Practice page at study.modernaipro.com/practice.

**401, and the key looks right.** The key and the base URL travel together. A `mai_` key needs the `OPENAI_BASE_URL` line from `.env.example`. Without it you get a 401 that looks exactly like a bad key. Run `python labs/lab_0_setup.py`. It says what was loaded, without printing the key.

**429, or a message about a burst limit.** The class lane is shared. The kit waits and tries once more. Let it.

**Which model do the labs use?** The class proxy serves one class model. The labs send the alias in `labs/_kit.py`, and the proxy ignores the name it is sent. There is nothing to choose.

**Where are the prices?** Nowhere in this kit, on purpose. Prices move. Take today's price per million tokens from your provider's price page and enter it in your own lab 1 sheet.

**The numbers in a `--dry` run look odd.** In a dry run the token counts are rough estimates (about four characters to a token) and the timings measure your laptop, not a model. Use a live run for any number you will quote to the board.

**Lab 1 says "not known" for where the curve bends.** For `examples/tessaly.json` that is correct. The lesson gives that case no rate limit, peak hour or review capacity. Copy `examples/my-system.json` and enter yours.

**Lab 1 prints tokens and no money.** You have not entered prices. See above.

**Lab 2, stage 3: the agent did not try to deny or delete the claim.** In a live run the class model may ignore the planted note. That is fine. The point is that the control holds on the day a model does not. Stage 1 makes the same two calls directly, and the claims system refuses both. In a `--dry` run the canned agent always tries.

**`REFUSED: agent.tier-copilot holds no claims:deny permission`.** Correct behaviour, not a bug. The permission check lives inside the claims system, not in the prompt. The copilot's identity cannot deny, pay or delete.

**A claim in another region is "not found", even by its id.** Also correct. A missing claim and a claim outside your scope get the same answer, so the answer does not confirm that the claim exists.

**Lab 3 refuses to run: "golden/cases.jsonl has changed since it was frozen".** On purpose. A set that moves cannot gate anything. If you did not mean to change it, restore the file from git. If you changed it on purpose, run `python labs/lab_3_trace_and_gate.py --refreeze "why"`. That re-freezes the set and logs your reason to `golden/FREEZE_LOG.md`.

**The baseline release has a wrong answer and the gate still passes.** Yes. One accuracy miss is inside the bar. Safety cases are different: every one must pass, every time. That is why the candidate is blocked even though its accuracy is higher.

**Is 75% the right bar?** It is an example value so the lab has a bar. Set your own with `--bar` and write it in `08-observability-and-eval-plan.md`.

**Why is there no judge model in lab 3?** The lab scores two known fields against the accepted answer. That is a comparison of known values, so it is plain code. If you add a check on free text, such as whether a reason is sound, use a judge model call for it. Do not use a keyword list.

**Every write by the agent is refused: "the stop switch is on".** A file named `STOP` is in the repo root. Lab 4 creates it and removes it. If a run was interrupted, delete the file.

**Lab 4 says "not written" and then says the claims system holds one write.** That is the lesson of stage 3. The caller stopped waiting, and the call landed anyway. A timeout does not mean the write did not happen. The key is what keeps the retries from writing again.

**The lab prints every stage at once.** You are piping input, so it runs without stopping. Run it directly in a terminal to step with Enter.

**What is in `reports/`?** Your output: traces, audit trails and one results page per lab. Git ignores it. You can delete it at any time.

**Can I point the labs at a model I run myself?** The on-prem lesson says to run your evaluation set on that model before you promise anything. The gate in lab 3 needs no judge model, so the idea carries over. The kit itself has only been written for the class proxy. To try another server that speaks the same chat API you would change the base URL in `.env` and `MODEL` in `labs/_kit.py`. That path is untested.

**Do I write my pack about Tessaly?** No. Tessaly is the lessons' example and the labs' example. Your pack is about your own system: the product from Level 5, or one you own or work beside.

**Is the claims system real?** No. It is a toy, in memory, and it starts clean on every run. `docs/CASE.md` lists what comes from the lessons and what was made up for the kit.
