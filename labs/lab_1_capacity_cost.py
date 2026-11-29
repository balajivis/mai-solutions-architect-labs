# -*- coding: utf-8 -*-
"""Lab 1 — WHAT DOES TEN TIMES THE LOAD COST, AND WHAT BREAKS FIRST?

Modern AI Pro · Level 6b · session: Architecture for Scale, Cost and Reliability

Finance's question. This file is a calculator: arithmetic on numbers you
enter. It calls no model and it knows no prices. Prices move; take today's
from your provider's price page and type them into your sheet.

It answers the four lines of the scale-and-cost page (pack part 5):

    1  cost per finished task, today      every retry, sub-step and stuck task included
    2  the load you are planning for      and the multiple it is of today's load
    3  where the curve bends              the load at which a limit is reached, and the cause
    4  what fails first                   the component, the load, and what the user sees

    python labs/lab_1_capacity_cost.py examples/tessaly.json       the lessons' case
    python labs/lab_1_capacity_cost.py examples/my-system.json     your system (copy it first)
    python labs/lab_1_capacity_cost.py my.json --from-traces reports/live/traces.jsonl
                                                                   use tokens measured by lab 3
    python labs/lab_1_capacity_cost.py --selftest                  check the arithmetic

How one finished task is costed (see `task_tokens` below, it is ten lines):

    steps            model calls in one task. Each step sends the history again,
                     so input grows: first, first + added, first + 2 × added, …
    fan_out          sub-tasks one task starts (1 = none). Each runs `steps` calls.
    retry_rate       share of calls sent a second time
    stuck_share      share of tasks that never finish. Each runs to `step_limit`
                     and its cost is carried by the tasks that do finish.

The model is deliberately simple. Past the first limit it does not pretend to
know your retry storm: you enter the retry rate you expect or have measured
there (`past_the_knee`), and it shows both lines.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from rich.table import Table          # noqa: E402

from _kit import REPORTS, ROOT, say   # noqa: E402


# ── the arithmetic ───────────────────────────────────────────────────────────

def task_tokens(pt: dict, steps: float | None = None) -> tuple[float, float]:
    """(input tokens, output tokens) for one task that runs `steps` model calls."""
    n = pt["steps"] if steps is None else steps
    fan = pt.get("fan_out") or 1
    retry = 1 + (pt.get("retry_rate") or 0)
    tokens_in = fan * (n * pt["tokens_in_first_step"] + pt.get("tokens_in_added_per_step", 0) * n * (n - 1) / 2)
    tokens_out = fan * n * pt["tokens_out_per_step"]
    return tokens_in * retry, tokens_out * retry


def per_finished_task(pt: dict) -> dict:
    """Tokens per FINISHED task. A stuck task finishes nothing, so the tasks
    that do finish carry its cost."""
    good_in, good_out = task_tokens(pt)
    stuck = pt.get("stuck_share") or 0
    out = {"good": (good_in, good_out), "stuck": None, "unbounded": False}
    if not stuck:
        out["finished"] = (good_in, good_out)
        return out
    if not pt.get("step_limit"):
        out["unbounded"] = True                 # no step limit: a stuck task has no ceiling
        out["finished"] = (good_in, good_out)
        return out
    s_in, s_out = task_tokens(pt, pt["step_limit"])
    out["stuck"] = (s_in, s_out)
    out["finished"] = ((good_in * (1 - stuck) + s_in * stuck) / (1 - stuck),
                       (good_out * (1 - stuck) + s_out * stuck) / (1 - stuck))
    return out


def money(tokens_in: float, tokens_out: float, prices: dict) -> float | None:
    p_in, p_out = prices.get("per_million_in"), prices.get("per_million_out")
    if p_in is None or p_out is None:
        return None
    return tokens_in / 1e6 * p_in + tokens_out / 1e6 * p_out


def loads_of(cfg: dict) -> list[tuple[str, float]]:
    load = cfg["load"]
    rows = [("today", load["today"]), ("planned", load.get("planned")), ("10× today", 10 * load["today"]),
            ("worst seen", load.get("worst"))]
    return sorted([(k, v) for k, v in rows if v], key=lambda r: r[1])


def limits_of(cfg: dict, tokens_per_task: float | None) -> list[dict]:
    """For each limit: the load at which demand in the busiest hour reaches it."""
    today = cfg["load"]["today"]
    busiest = (cfg.get("peak") or {}).get("busiest_hour_tasks_today")
    rows = []
    for lim in cfg.get("limits") or []:
        per_task = lim.get("per_task")
        if per_task is None and lim.get("unit") == "tokens":
            per_task = tokens_per_task
        cap = lim.get("capacity_per_minute")
        if not (busiest and per_task and cap):
            rows.append({"component": lim["component"], "knee": None,
                         "why": "needs busiest_hour_tasks_today, per_task and capacity_per_minute"})
            continue
        demand_today = busiest / 60 * per_task                      # units a minute in the busiest hour, today
        rows.append({"component": lim["component"], "unit": lim.get("unit", "calls"),
                     "demand_today": demand_today, "capacity": cap,
                     "knee": today * cap / demand_today,
                     "use": lambda load, d=demand_today, c=cap: d * load / today / c})
    rv = cfg.get("review") or {}
    need = ("share_waiting_for_a_person", "reviewers", "minutes_per_item", "review_hours_per_day", "working_days_per_period")
    if all(rv.get(k) for k in need):
        cap = rv["reviewers"] * rv["review_hours_per_day"] * 60 / rv["minutes_per_item"] * rv["working_days_per_period"]
        share, days = rv["share_waiting_for_a_person"], rv["working_days_per_period"]
        rows.append({"component": "the people (review queue)", "unit": "items", "capacity": cap, "share": share,
                     "days": days, "knee": cap / share, "use": lambda load, c=cap, s=share: load * s / c})
    elif rv:
        rows.append({"component": "the people (review queue)", "knee": None, "why": "fill in every line under review"})
    return rows


def queue_note(row: dict, load: float) -> str:
    """Past the review queue's limit: how fast the backlog grows."""
    waiting = load * row["share"]
    if waiting <= row["capacity"]:
        return ""
    extra_a_day = (waiting - row["capacity"]) / row["days"]
    a_day = row["capacity"] / row["days"]
    return (f"{waiting - row['capacity']:,.0f} more items than the reviewers can clear; the backlog passes "
            f"one working day of review after {a_day / extra_a_day:.1f} working days")


def analyse(cfg: dict) -> dict:
    measured = cfg.get("measured") or {}
    prices = cfg.get("prices") or {}
    pt = cfg.get("per_task") or {}
    tok = None
    if measured.get("tokens_in_per_task") is not None and measured.get("tokens_out_per_task") is not None:
        tok = {"finished": (measured["tokens_in_per_task"], measured["tokens_out_per_task"]),
               "good": None, "stuck": None, "unbounded": False, "source": "measured"}
    elif pt.get("steps") and pt.get("tokens_in_first_step") is not None and pt.get("tokens_out_per_step") is not None:
        tok = {**per_finished_task(pt), "source": "estimated from per_task"}
    derived = money(*tok["finished"], prices) if tok else None
    cost = measured.get("cost_per_task") if measured.get("cost_per_task") is not None else derived
    cost_source = ("measured" if measured.get("cost_per_task") is not None
                   else "tokens × the prices you entered" if derived is not None else None)
    limits = limits_of(cfg, sum(tok["finished"]) if tok else None)
    known = [r for r in limits if r.get("knee")]
    first = min(known, key=lambda r: r["knee"]) if known else None
    past = (cfg.get("past_the_knee") or {}).get("retry_rate")
    retry_now = pt.get("retry_rate") or 0
    rows = []
    for name, load in loads_of(cfg):
        over = bool(first and load > first["knee"])
        bent = cost * (1 + past) / (1 + retry_now) if (cost is not None and over and past is not None) else None
        rows.append({"name": name, "load": load, "multiple": load / cfg["load"]["today"],
                     "holds": None if cost is None else cost * load, "past_knee": over,
                     "bent": None if bent is None else bent * load})
    return {"tokens": tok, "cost": cost, "cost_source": cost_source, "derived": derived,
            "limits": limits, "first": first, "rows": rows}


def from_traces(path: Path) -> tuple[float, float, int, int]:
    """Tokens per finished task from lab 3's trace file: every run's tokens,
    divided by the runs that wrote a result."""
    outcomes = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if '"outcome"' in x]
    outcomes = [x for x in outcomes if x.get("span") == "outcome"]
    done = sum(1 for x in outcomes if x.get("written"))
    if not done:
        sys.exit(f"no finished runs in {path}")
    return (sum(x["prompt_tokens"] for x in outcomes) / done,
            sum(x["completion_tokens"] for x in outcomes) / done, done, len(outcomes))


# ── the page ─────────────────────────────────────────────────────────────────

def fmt_money(x: float | None, cur: str) -> str:
    """Two decimals for amounts of 1 and up; up to four for a small cost per task."""
    if x is None:
        return "—"
    return f"{cur}{x:,.2f}" if x >= 1 else f"{cur}{x:,.4f}".rstrip("0").rstrip(".")


def report(cfg: dict, r: dict) -> list[str]:
    cur, period = cfg.get("currency", "$"), cfg.get("period", "month")
    task = cfg.get("finished_task", "task")
    tok, first = r["tokens"], r["first"]
    say(f"\n[bold]{cfg.get('system', 'your system')}[/bold] · a finished task is: {task}\n")

    if tok:
        fin_in, fin_out = tok["finished"]
        say(f"  tokens per finished task ({tok['source']}): {fin_in:,.0f} in + {fin_out:,.0f} out = {fin_in + fin_out:,.0f}")
        if tok.get("good") and tok.get("stuck"):
            g, s = sum(tok["good"]), sum(tok["stuck"])
            say(f"  a task that finishes uses {g:,.0f}; a stuck task runs to the step limit and uses {s:,.0f} "
                f"({s / g:.1f}× a good one)")
        if tok.get("unbounded"):
            say("  [red]stuck_share is set and step_limit is not: a stuck task has no ceiling, so no number here "
                "includes it. What stops a loop?[/red]")
    if r["cost"] is None:
        say("  [yellow]no cost per task yet: enter prices (per_million_in, per_million_out) from your provider's "
            "price page, or a measured cost_per_task[/yellow]")
    else:
        say(f"  cost per finished task: [bold]{fmt_money(r['cost'], cur)}[/bold] ({r['cost_source']})"
            + (f" · the token estimate gives {fmt_money(r['derived'], cur)}"
               if r["cost_source"] == "measured" and r["derived"] is not None else ""))

    t = Table(title=f"cost a {period}")
    for col in ("load", f"tasks a {period}", "× today", "if the cost per task holds", "with your past-the-knee retry rate"):
        t.add_column(col, justify="right" if col != "load" else "left")
    for row in r["rows"]:
        t.add_row(row["name"], f"{row['load']:,.0f}", f"{row['multiple']:.1f}×", fmt_money(row["holds"], cur),
                  fmt_money(row["bent"], cur) if row["bent"] is not None else ("past the knee" if row["past_knee"] else ""))
    say(t)

    if r["limits"]:
        t = Table(title="how full each limit is in the busiest hour")
        t.add_column("component")
        for row in r["rows"]:
            t.add_column(row["name"], justify="right")
        t.add_column(f"reached at (tasks a {period})", justify="right")
        for lim in r["limits"]:
            if not lim.get("knee"):
                t.add_row(lim["component"], *["?" for _ in r["rows"]], f"[yellow]{lim['why']}[/yellow]")
                continue
            cells = []
            for row in r["rows"]:
                u = lim["use"](row["load"])
                cells.append(f"[red]{u:.0%}[/red]" if u > 1 else f"{u:.0%}")
            t.add_row(lim["component"], *cells, f"{lim['knee']:,.0f}")
        say(t)
        for lim in r["limits"]:
            if lim.get("share"):
                for row in r["rows"]:
                    note = queue_note(lim, row["load"])
                    if note:
                        say(f"  review queue at {row['name']}: {note}")

    today, planned = cfg["load"]["today"], cfg["load"].get("planned")
    lines = [
        f"1. Cost per finished task, today: {fmt_money(r['cost'], cur) if r['cost'] is not None else '(not known yet)'}"
        + (f" ({r['cost_source']})" if r["cost_source"] else ""),
        f"2. The load you are planning for: {planned:,.0f} tasks a {period}, {planned / today:.1f}× today's {today:,.0f}"
        if planned else "2. The load you are planning for: (enter load.planned)",
        (f"3. Where the curve bends: at about {first['knee']:,.0f} tasks a {period}, "
         f"{first['knee'] / today:.1f}× today. Cause: {first['component']} is full in the busiest hour."
         if first else "3. Where the curve bends: (not known: fill in peak, limits and review)"),
        (f"4. What fails first: {first['component']}, at about {first['knee']:,.0f} tasks a {period}. "
         "What the user sees then: (your choice: queue, slow down, hand to a person, or refuse)"
         if first else "4. What fails first, and what the user sees: (not known yet)"),
    ]
    say("\n[bold]The four lines for artefact 05 (scale and cost)[/bold]")
    for line in lines:
        say("  " + line)
    if first and planned and first["knee"] < planned:
        say(f"\n  [red]The planned load is past the first limit ({first['component']}).[/red] "
            "The board will ask what the user sees there.")
    return lines


# ── self-test: the arithmetic, checked against sums done by hand ─────────────

def selftest() -> int:
    def near(a, b, tol=1e-6):
        assert abs(a - b) <= tol * max(1, abs(b)), f"{a} != {b}"

    # the lessons' case: $0.42 a claim at 2,100 · 17,500 · about 29,000 claims a month
    cfg = json.loads((ROOT / "examples" / "tessaly.json").read_text(encoding="utf-8"))
    rows = {x["name"]: x for x in analyse(cfg)["rows"]}
    near(rows["today"]["holds"], 882.00)
    near(rows["planned"]["holds"], 7350.00)
    near(rows["worst seen"]["holds"], 12180.00)
    near(rows["10× today"]["holds"], 8820.00)

    # tokens: 4 steps, 1,000 in at first, 500 more each step, 100 out a step
    pt = {"steps": 4, "tokens_in_first_step": 1000, "tokens_in_added_per_step": 500, "tokens_out_per_step": 100}
    assert task_tokens(pt) == (7000.0, 400.0)                       # 4×1000 + 500×(0+1+2+3)
    near(task_tokens({**pt, "retry_rate": 0.1})[0], 7700)
    near(task_tokens({**pt, "fan_out": 3})[0], 21000)
    # stuck tasks: 2% run to a 10-step limit (10×1000 + 500×45 = 32,500 in)
    fin = per_finished_task({**pt, "stuck_share": 0.02, "step_limit": 10})
    assert fin["stuck"] == (32500.0, 1000.0)
    near(fin["finished"][0], (7000 * 0.98 + 32500 * 0.02) / 0.98)
    assert per_finished_task({**pt, "stuck_share": 0.02})["unbounded"] is True
    # money with made-up unit prices (1 and 2 per million): 7000/1e6×1 + 400/1e6×2
    near(money(7000, 400, {"per_million_in": 1.0, "per_million_out": 2.0}), 0.0078)
    assert money(7000, 400, {}) is None

    # limits: 1,000 tasks today, 60 in the busiest hour = 1 a minute
    cfg = {"load": {"today": 1000, "planned": 20000}, "peak": {"busiest_hour_tasks_today": 60},
           "per_task": pt, "prices": {"per_million_in": 1.0, "per_million_out": 2.0},
           "limits": [{"component": "system of record", "unit": "calls", "per_task": 4, "capacity_per_minute": 20},
                      {"component": "model rate limit", "unit": "tokens", "capacity_per_minute": 74000}],
           "review": {"share_waiting_for_a_person": 0.1, "reviewers": 1, "minutes_per_item": 6,
                      "review_hours_per_day": 5, "working_days_per_period": 20},
           "past_the_knee": {"retry_rate": 0.5}}
    r = analyse(cfg)
    by = {x["component"]: x for x in r["limits"]}
    near(by["system of record"]["knee"], 5000)                      # 4 calls a minute today, limit 20
    near(by["model rate limit"]["knee"], 10000)                     # 7,400 tokens a minute today, limit 74,000
    near(by["the people (review queue)"]["knee"], 10000)            # 1,000 items a period, 1 in 10 waits
    assert r["first"]["component"] == "system of record"
    near(by["system of record"]["use"](10000), 2.0)
    assert "after 1.0 working days" in queue_note(by["the people (review queue)"], 20000)
    planned = next(x for x in r["rows"] if x["name"] == "planned")
    near(planned["holds"], 0.0078 * 20000)
    near(planned["bent"], 0.0078 * 1.5 * 20000)                     # past the knee, retries go from 0 to 0.5
    assert next(x for x in r["rows"] if x["name"] == "today")["bent"] is None
    print("selftest: 21 checks passed (the Tessaly figures from the lesson, token sums, stuck tasks, limits, the review queue)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Lab 1: cost per finished task, the knee, and what fails first.")
    ap.add_argument("sheet", nargs="?", type=Path, help="your numbers, as JSON (start from examples/my-system.json)")
    ap.add_argument("--from-traces", type=Path, help="take tokens per finished task from a lab 3 trace file")
    ap.add_argument("--selftest", action="store_true", help="check the arithmetic against sums done by hand")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.sheet:
        ap.error("give a sheet, for example: python labs/lab_1_capacity_cost.py examples/tessaly.json")
    cfg = json.loads(a.sheet.read_text(encoding="utf-8"))
    if not (cfg.get("load") or {}).get("today"):
        sys.exit("load.today is empty. If nobody has counted, write that on your system sheet, then count.")
    if a.from_traces:
        t_in, t_out, done, runs = from_traces(a.from_traces)
        cfg.setdefault("measured", {}).update(tokens_in_per_task=t_in, tokens_out_per_task=t_out)
        say(f"[dim]from {a.from_traces}: {runs} runs, {done} finished · {t_in:,.0f} in + {t_out:,.0f} out per finished task[/dim]")
    lines = report(cfg, analyse(cfg))
    REPORTS.mkdir(exist_ok=True)
    out = REPORTS / f"lab1-{a.sheet.stem}.md"
    out.write_text(f"# Scale and cost: {cfg.get('system', a.sheet.stem)}\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
    say(f"\n  [green]wrote {out.relative_to(ROOT)}[/green] · copy the four lines into artefacts/05-scale-and-cost.md\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
