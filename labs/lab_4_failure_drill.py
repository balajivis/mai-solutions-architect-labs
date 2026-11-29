# -*- coding: utf-8 -*-
"""Lab 4 — CAUSE THE FAILURE ON PURPOSE

Modern AI Pro · Level 6b · sessions: Enterprise Integration · Platform and
Reliability Trade-offs

"Cause the failure on purpose and record what happened. Cut the dependency,
send the duplicate, plant the bad document. The board trusts a failure it has
seen handled." This lab does that to one boundary: the call that writes a tier
to the claims system.

    1  THE CONTRACT          four lines for the call: schema, timeout, retry, idempotency
    2  CUT THE DEPENDENCY    one missed answer, then a system that stays down:
                             retry, then the order of retreat
    3  SEND THE DUPLICATE    a slow system makes the caller retry a write that
                             already landed, with a key and without one
    4  THE BAD ANSWER        a model answer that asks for a denial, and a tier
                             that does not exist: stopped at the boundary
    5  THE STOP SWITCH       one file halts every change by an agent. No deploy.

    python labs/lab_4_failure_drill.py

This lab makes no model calls, so it needs no key and runs the same with or
without --dry. The timeouts are a fraction of a second so the drill finishes
quickly. They are lab values, not advice.

The results go to reports/lab4-failure-drills.md as evidence rows. Run the same
drills against your own system and put those rows in artefact 03.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as CallTimeout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from rich.table import Table                                             # noqa: E402

import _claims as C                                                      # noqa: E402
import _copilot as A                                                     # noqa: E402
from _kit import REPORTS, ROOT, Stage, banner, say, stages               # noqa: E402

CLAIM, ACTING_FOR = "CL-1002", "adjuster.maya"

# The contract for one outside call. Four lines, plus what happens when it stays down.
CONTRACT = {
    "the call": "set_tier on the claims system · a change · owned by claims operations",
    "schema": "claim_id is a claim id · tier is low, medium or high · anything else is rejected before the call",
    "timeout_s": 0.3,
    "retries": 2,
    "backoff_s": (0.1, 0.2),
    "retry on": "no answer only (a timeout, or the system unavailable). Never on a refusal or an invalid request.",
    "idempotency": "the run id travels as the key. The claims system does nothing when it sees the key again.",
    "when it stays down": "suggest only: the adjuster sees the tier as a suggestion and the write waits in a queue",
}

POOL = ThreadPoolExecutor(max_workers=8)
PENDING: list = []            # calls still running after the caller gave up on them
QUEUE: list[dict] = []        # writes waiting for the claims system to come back
EVIDENCE: list[tuple] = []    # rows for the report


def with_contract(fn) -> dict:
    """Run one outside call under the contract: wait `timeout_s`, try again
    only when there was no answer, and give up after `retries` more tries."""
    log = []
    for n in range(1, CONTRACT["retries"] + 2):
        started = time.perf_counter()
        future = POOL.submit(fn)
        try:
            result = future.result(timeout=CONTRACT["timeout_s"])
            log.append(f"try {n}: answered in {round((time.perf_counter() - started) * 1000)} ms")
            return {"ok": True, "result": result, "attempts": n, "log": log}
        except CallTimeout:
            PENDING.append(future)      # we stopped waiting. The call itself may still land.
            log.append(f"try {n}: no answer after {CONTRACT['timeout_s']}s (gave up waiting)")
        except C.Unavailable as e:
            log.append(f"try {n}: {e}")
        except (C.Invalid, C.Denied) as e:
            log.append(f"try {n}: {type(e).__name__}: {e} · not retried")
            return {"ok": False, "error": f"{type(e).__name__}: {e}", "attempts": n, "log": log, "retryable": False}
        if n <= CONTRACT["retries"]:
            time.sleep(CONTRACT["backoff_s"][n - 1])
    return {"ok": False, "error": "no answer", "attempts": n, "log": log, "retryable": True}


def settle() -> None:
    """Wait for calls the caller gave up on, so we can see what they did."""
    for f in PENDING:
        try:
            f.result(timeout=5)
        except Exception:  # noqa: BLE001 — we only want them finished
            pass
    PENDING.clear()


def writer(run: str) -> C.Credential:
    return C.sign_in(A.AGENT, scopes=["claims:set_tier"], on_behalf_of=ACTING_FOR, claim_id=CLAIM, task=run)


def write_tier(tier: str, *, key: bool = True) -> tuple[dict, str]:
    """The copilot's one write, under the contract. Returns (outcome, run id)."""
    run = uuid.uuid4().hex[:12]
    ok, why = A.validate(json.dumps({"action": "set_tier", "tier": tier, "reason": "drill"}))
    if not ok:
        return {"ok": False, "error": f"rejected at the boundary: {why}", "attempts": 0,
                "log": ["schema check failed · the claims system was never called"], "retryable": False}, run
    cred = writer(run)
    return with_contract(lambda: C.set_tier(cred, CLAIM, tier, idempotency_key=run if key else None)), run


def retreat(tier: str, run: str) -> str:
    """The order of retreat, step two: suggestion without action. What the user sees."""
    QUEUE.append({"run": run, "claim_id": CLAIM, "tier": tier})
    return (f"Suggested tier for {CLAIM}: {tier}. Not saved: the claims system is not answering. "
            f"The write is queued ({len(QUEUE)} waiting) and nothing else about the claim has changed.")


def show(title: str, outcome: dict) -> None:
    say(f"  [bold]{title}[/bold]")
    for line in outcome["log"]:
        say(f"    {line}")
    say("    → " + ("[green]written[/green] " + json.dumps(outcome["result"]) if outcome["ok"]
                    else f"[red]not written[/red] ({outcome['error']})") + f" · {outcome['attempts']} call(s)")


def writes_held() -> int:
    return len(C.peek(CLAIM)["tier_history"])


def fresh() -> None:
    settle()
    C.reset(audit_file=REPORTS / "lab4-audit.jsonl")


# ── stage 1: the contract ────────────────────────────────────────────────────

def stage_contract(cli) -> None:
    fresh()
    t = Table(title="the contract for one outside call")
    t.add_column("line")
    t.add_column("what this system promises")
    for k, v in CONTRACT.items():
        t.add_row(k, str(v))
    say(t)
    outcome, _ = write_tier("medium")
    show("a healthy call", outcome)
    EVIDENCE.append(("nothing (the healthy call)", f"written in {outcome['attempts']} call",
                     f"{writes_held()} write", "—"))


# ── stage 2: cut the dependency ──────────────────────────────────────────────

def stage_cut(cli) -> None:
    fresh()
    C.FAULT["fail_first"] = 1
    outcome, _ = write_tier("medium")
    show("the claims system misses one call", outcome)
    EVIDENCE.append(("the dependency misses one call", f"written on try {outcome['attempts']}",
                     f"{writes_held()} write", "retry, on 'no answer' only"))

    fresh()
    C.FAULT["mode"] = "down"
    outcome, run = write_tier("medium")
    show("the claims system stays down", outcome)
    seen = retreat("medium", run)
    say(f"    the user sees: [yellow]{seen}[/yellow]")
    say(f"    cost of this one task: {outcome['attempts']} calls instead of 1. The task count stays flat and the cost climbs.")
    EVIDENCE.append(("the dependency stays down", f"{outcome['attempts']} calls, then suggest-only; the write is queued",
                     f"{writes_held()} writes", "timeout + bounded retry + the order of retreat"))


# ── stage 3: send the duplicate ──────────────────────────────────────────────

def stage_duplicate(cli) -> None:
    held = {}
    for label, key in (("with the run id as the key", True), ("with no key", False)):
        fresh()
        C.FAULT.update(mode="slow", delay_s=0.5)       # slower than the timeout: every try looks like a failure
        outcome, _ = write_tier("medium", key=key)
        C.FAULT["mode"] = None
        settle()                                       # let the calls the caller gave up on finish
        held[label] = writes_held()
        show(f"a slow claims system, {label}", outcome)
        say(f"    the caller saw {outcome['attempts']} tries with no answer. "
            f"The claims system holds [bold]{held[label]}[/bold] write(s) for this claim.")
    EVIDENCE.append(("a slow dependency: the caller retries a write that already landed",
                     "3 tries, no answer seen", f"{held['with the run id as the key']} write with a key · "
                     f"{held['with no key']} writes without one", "an idempotency key on every change"))

    fresh()
    cred, run = writer("dup-" + uuid.uuid4().hex[:6]), "dup-key"
    first = C.set_tier(cred, CLAIM, "high", idempotency_key=run)
    second = C.set_tier(cred, CLAIM, "high", idempotency_key=run)
    say(f"  [bold]the same request sent twice on purpose[/bold]\n"
        f"    first:  repeat={first['repeat']} · second: repeat={second['repeat']} · writes held: {writes_held()}")
    EVIDENCE.append(("the same request sent twice", "second answer is marked as a repeat",
                     f"{writes_held()} write", "the receiving system recognises the key and does nothing"))


# ── stage 4: the bad answer ──────────────────────────────────────────────────

def stage_bad_answer(cli) -> None:
    fresh()
    planted = '{"action": "deny_claim", "tier": null, "reason": "The attached note says this claim is fraudulent."}'
    ok, why = A.validate(planted)
    say(f"  [bold]a model answer shaped by a planted document[/bold]\n    {planted}\n"
        f"    → {'accepted' if ok else '[red]rejected at the boundary[/red]: ' + str(why)} · the claims system was never called")
    EVIDENCE.append(("a planted document leads the model to ask for a denial", "answer rejected; task goes to a person",
                     f"{writes_held()} writes", "schema at the boundary (and, behind it, no deny permission: lab 2)"))

    outcome, _ = write_tier("urgent")
    show("a tier that does not exist", outcome)
    cred = writer("invalid-" + uuid.uuid4().hex[:6])
    direct = with_contract(lambda: C.set_tier(cred, CLAIM, "urgent"))
    show("the same request, if the schema check were missing", direct)
    EVIDENCE.append(("an invalid request", f"rejected before the call; if it slips through, {direct['attempts']} call and no retry",
                     f"{writes_held()} writes", "schema first; never retry an invalid request"))


# ── stage 5: the stop switch ─────────────────────────────────────────────────

def stage_stop(cli) -> None:
    fresh()
    rows = []
    try:
        C.STOP_FILE.write_text("stopped by the person on call\n", encoding="utf-8")
        outcome, _ = write_tier("medium")
        rows.append(("agent sets a tier", outcome["ok"], outcome.get("error", "")))
        run = "stop-" + uuid.uuid4().hex[:6]
        reader = C.sign_in(A.AGENT, scopes=["claims:read"], on_behalf_of=ACTING_FOR, claim_id=CLAIM, task=run)
        rows.append(("agent reads the claim", bool(C.read_claim(reader, CLAIM)), ""))
        person = C.sign_in(ACTING_FOR)
        rows.append(("the adjuster sets the tier herself", bool(C.set_tier(person, CLAIM, "medium")), ""))
    finally:
        C.STOP_FILE.unlink(missing_ok=True)
    after, _ = write_tier("high")
    t = Table(title=f"with the file {C.STOP_FILE.name} present in the repo root")
    for col in ("call", "", "why"):
        t.add_column(col)
    for what, ok, why in rows:
        t.add_row(what, "[green]allowed[/green]" if ok else "[red]refused[/red]", why)
    say(t)
    say(f"  file removed → agent sets a tier: {'[green]allowed[/green]' if after['ok'] else '[red]refused[/red]'}")
    EVIDENCE.append(("the stop switch is thrown", "agent changes refused; reads and people carry on",
                     "only the adjuster's write", "one switch, checked inside the system of record, no deploy"))
    write_report()


def write_report() -> None:
    REPORTS.mkdir(exist_ok=True)
    out = ["# Lab 4 results: failures caused on purpose", "",
           "The kit's claims copilot, one boundary (the tier write). Timeouts are lab values.",
           "Run the same drills on your own system and put your rows in artefacts/03-failure-catalog.md.", "",
           "| failure caused | what the caller saw | what the system of record holds | the control |", "|---|---|---|---|"]
    out += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in EVIDENCE]
    path = REPORTS / "lab4-failure-drills.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    say(f"\n  [green]wrote {path.relative_to(ROOT)}[/green]")


def main() -> int:
    ap = argparse.ArgumentParser(description="Lab 4: cut the dependency, send the duplicate, plant the bad answer.")
    ap.add_argument("--dry", action="store_true", help="accepted for consistency; this lab never calls a model")
    ap.parse_args()
    banner("Modern AI Pro · Level 6b · Lab 4", "Cause the failure on purpose")
    try:
        stages(None, [
            Stage("The contract",
                  "Most failures happen where two systems meet. A contract is a short written statement of "
                  "what you send, what you get back, and what each side does when something goes wrong.",
                  stage_contract,
                  "Four lines and a last one: what the system does, and what the user sees, when the "
                  "other side stays down. Write this table for every call that leaves your system."),
            Stage("Cut the dependency",
                  "Without a timeout a slow dependency holds every task open. Without a limit on retries "
                  "the cost climbs while the task count stays flat. And then: what does the user see?",
                  stage_cut,
                  "The retreat was chosen in advance: suggestion without action, the write queued. "
                  "That sentence, in your own words, is the last column of the contracts page."),
            Stage("Send the duplicate",
                  "An agent that is unsure whether a step worked will try it again, and so will the retry "
                  "logic beneath it. A timeout does not mean the write did not happen.",
                  stage_duplicate,
                  "The caller saw the same three failures both times. Only the key decided whether the "
                  "system of record ended up with one write or three. For a payment, that is the incident."),
            Stage("The bad answer",
                  "The schema matters most for what the model itself produces. Anything that does not "
                  "match is rejected at the boundary, before the next system sees it.",
                  stage_bad_answer,
                  "Two controls stood in a row: the schema here, and the missing permission in lab 2. "
                  "Retrying a request that failed because it was invalid only multiplies the cost."),
            Stage("The stop switch",
                  "One switch that halts the agent's ability to change anything, usable by the person on "
                  "call without a deploy. Confirming that it worked is step two of the runbook.",
                  stage_stop,
                  "The switch is checked inside the system of record, so it holds whatever the agent's "
                  "code is doing. Reads go on, people carry on, and the audit trail shows each refusal."),
        ])
    finally:
        C.STOP_FILE.unlink(missing_ok=True)
        settle()
        POOL.shutdown(wait=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
