# -*- coding: utf-8 -*-
"""Shared plumbing for the Solutions Architect kit. Small on purpose: open it.

The labs import a handful of things:

    client()        an OpenAI client pointed at the class proxy (your .env)
    dry_client()    the same call shape with no network, for --dry runs
    chat()          one metered, traced model call that returns text
    chat_tools()    the same, for a tool-calling loop (returns the message)
    trace()         one JSON line per span, all tied together by a run id
    meter           running token and call tally for the session
    stages()        the walkthrough loop: Enter runs a stage, s skips, q quits;
                    piped input runs everything without stopping

This is the same plumbing as the FDE Field Kit, with one addition the Level 6b
lessons ask for: every trace line can carry a `run` id, so one bad run can be
replayed from the trace alone.
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"            # gitignored: your output, not the kit's

console = Console()
say = console.print


def rule(title: str) -> None:
    say(Rule(f"[bold]{title}[/bold]", style="blue"))


def banner(course_line: str, title: str) -> None:
    say(Panel.fit(f"[bold]{course_line}[/bold]\n{title}", border_style="blue"))


# ── env + client ─────────────────────────────────────────────────────────────

PROXY = "https://learn.modernaipro.com/api/llm/v1"
MODEL = "mai"  # the proxy serves one class model and ignores this value, by design


def client():
    """Load .env and return a client on the class proxy. Fails with the fix, not a trace.

    MAI_API_KEY is accepted as a second name for the key, because the Practice
    page uses that name."""
    from dotenv import load_dotenv
    from openai import OpenAI

    load_dotenv(ROOT / ".env")
    key = (os.environ.get("OPENAI_API_KEY", "") or os.environ.get("MAI_API_KEY", "")).strip()
    if not key or key.startswith("paste-your"):
        say(
            "\n[red]✗ No key found.[/red] Copy .env.example to .env and paste your practice key into\n"
            "  OPENAI_API_KEY. Your practice key is in your welcome email; replace it on the\n"
            "  Practice page at [bold]study.modernaipro.com/practice[/bold].\n"
            "  No key yet? Every lab also runs with [bold]--dry[/bold] (canned answers, no network).\n"
        )
        sys.exit(1)
    os.environ["OPENAI_API_KEY"] = key  # the SDK reads this one
    if not os.environ.get("OPENAI_BASE_URL", "").strip():
        os.environ["OPENAI_BASE_URL"] = PROXY
        say("[dim](no OPENAI_BASE_URL in .env, so the class proxy is used)[/dim]")
    return OpenAI()


# ── the dry client: same call shape, no network ──────────────────────────────

def _estimate_tokens(text: str) -> int:
    """A rough count for dry runs only (about four characters per token).
    A real run reports the provider's own count; this is a placeholder."""
    return max(1, len(text) // 4)


class DryClient:
    """Stands in for the OpenAI client when a lab runs with --dry.

    `respond(messages, kw)` is supplied by the lab. It returns either the text
    of the answer, or a list of (tool_name, arguments_dict) for a tool-calling
    turn. The object that comes back has the same fields the labs read from a
    real response, so the code path after the call is identical."""

    is_dry = True

    def __init__(self, respond):
        self._respond = respond
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, model: str, messages: list[dict], **kw):
        out = self._respond(messages, kw)
        sent = json.dumps(messages, default=str)
        if isinstance(out, str):
            content, calls = out, None
        else:
            content = None
            calls = [SimpleNamespace(id=f"dry-{uuid.uuid4().hex[:6]}", type="function",
                                     function=SimpleNamespace(name=name, arguments=json.dumps(args)))
                     for name, args in out]
        made = content if content is not None else json.dumps(out)
        usage = SimpleNamespace(prompt_tokens=_estimate_tokens(sent),
                                completion_tokens=_estimate_tokens(made),
                                total_tokens=_estimate_tokens(sent) + _estimate_tokens(made))
        msg = SimpleNamespace(role="assistant", content=content, tool_calls=calls)
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)], usage=usage)


def dry_client(respond) -> DryClient:
    return DryClient(respond)


# ── the session meter ────────────────────────────────────────────────────────

@dataclass
class Meter:
    """Running cost awareness. Every model call feeds it; print it any time."""
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    by_label: dict = field(default_factory=dict)

    def add(self, usage, label: str = "call") -> None:
        if not usage:
            return
        self.calls += 1
        self.prompt_tokens += usage.prompt_tokens or 0
        self.completion_tokens += usage.completion_tokens or 0
        row = self.by_label.setdefault(label, [0, 0])
        row[0] += 1
        row[1] += (usage.total_tokens or 0)

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    def show(self) -> None:
        parts = " · ".join(f"{k} ×{v[0]} ({v[1]} tok)" for k, v in self.by_label.items())
        say(f"[dim]meter: {self.calls} calls · {self.total_tokens} tokens · {parts}[/dim]")


meter = Meter()
last_usage = {"prompt_tokens": 0, "completion_tokens": 0}   # of the most recent model call


# ── tracing: one JSON line per span, tied together by a run id ───────────────
# A trace answers the questions you are asked after something goes wrong. The
# Level 6b lesson lists five things a run must record: the trigger, every
# retrieval, every model call, every tool call and the outcome. Each is one
# line here, and every line of one run carries the same `run` id.
#
#   file    traces.jsonl in the repo root (set MAI_TRACE_FILE to move it)
#   format  JSON Lines, append-only, so a crash never corrupts it
#   off     MAI_TRACE=0

SESSION_ID = uuid.uuid4().hex[:8]    # groups the lines of one process run
_trace_file: Path | None = None


def set_trace_file(path: Path) -> None:
    """A lab can send its traces to its own file (lab 3 does, under reports/)."""
    global _trace_file
    _trace_file = path
    path.parent.mkdir(parents=True, exist_ok=True)


def trace_file() -> Path:
    return _trace_file or Path(os.environ.get("MAI_TRACE_FILE", str(ROOT / "traces.jsonl")))


def trace(record: dict) -> None:
    """Append one JSON object to the trace file. Never raises: tracing that can
    break the system it watches is worse than none."""
    if os.environ.get("MAI_TRACE", "1") == "0":
        return
    try:
        record = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                  "session": SESSION_ID, **record}
        with trace_file().open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
    except Exception:  # noqa: BLE001 — a full disk must not stop the lab
        pass


def _call(cli, messages: list[dict], label: str, run: str | None, kw: dict):
    """One model call with the meter, the trace line and one wait on a 429."""
    started = time.perf_counter()
    for attempt in (1, 2):
        try:
            resp = cli.chat.completions.create(model=MODEL, messages=messages, **kw)
            break
        except Exception as e:  # noqa: BLE001
            if attempt == 1 and "429" in str(e):
                say("[dim](burst limit: waiting 25s, the class lane is shared)[/dim]")
                time.sleep(25)
                continue
            trace({"run": run, "span": "model", "label": label, "model": MODEL, "ok": False,
                   "error": f"{type(e).__name__}: {e}", "retried": attempt > 1,
                   "ms": round((time.perf_counter() - started) * 1000), "messages": messages})
            raise
    meter.add(resp.usage, label)
    last_usage["prompt_tokens"] = getattr(resp.usage, "prompt_tokens", 0) or 0
    last_usage["completion_tokens"] = getattr(resp.usage, "completion_tokens", 0) or 0
    msg = resp.choices[0].message
    calls = [{"name": t.function.name, "arguments": t.function.arguments} for t in (msg.tool_calls or [])]
    trace({"run": run, "span": "model", "label": label, "model": MODEL, "ok": True,
           "dry": bool(getattr(cli, "is_dry", False)), "retried": attempt > 1,
           "ms": round((time.perf_counter() - started) * 1000),
           "prompt_tokens": getattr(resp.usage, "prompt_tokens", None),
           "completion_tokens": getattr(resp.usage, "completion_tokens", None),
           "messages": messages, "output": msg.content, "tool_calls": calls})
    return msg


def chat(cli, messages: list[dict], label: str = "chat", run: str | None = None, **kw) -> str:
    """One metered, traced chat call. kw passes through (max_tokens, response_format, ...)."""
    return (_call(cli, messages, label, run, kw).content or "").strip()


def chat_tools(cli, messages: list[dict], tools: list[dict], label: str = "agent",
               run: str | None = None):
    """The same call for a tool-calling loop. Returns the message, because the
    loop needs `tool_calls` as well as the text."""
    return _call(cli, messages, label, run, {"tools": tools, "tool_choice": "auto"})


# ── the walkthrough loop ─────────────────────────────────────────────────────
# Every stage has the same shape: why it matters, the demonstration, and what
# the thing you just saw proves. Claim, evidence, conclusion.

@dataclass
class Stage:
    title: str
    why: str          # shown before the demonstration
    fn: object        # callable(cli)
    logic: str        # what the evidence supports, shown after


def stages(cli, steps: list[Stage]) -> None:
    """Run the stages. In a terminal: Enter, s or q. Piped input runs them all."""
    interactive = sys.stdin.isatty()
    for i, st in enumerate(steps, 1):
        rule(f"Stage {i}/{len(steps)} · {st.title}")
        say(Panel(st.why.strip(), title="[bold]why[/bold]", title_align="left",
                  border_style="blue", padding=(0, 2)))
        if interactive:
            ans = input("  Enter to run · s skip · q quit > ").strip().lower()
            if ans == "q":
                break
            if ans == "s":
                continue
        st.fn(cli)
        say(Panel(st.logic.strip(), title="[bold]what it shows[/bold]", title_align="left",
                  border_style="green", padding=(0, 2)))
        if meter.calls:
            meter.show()
    say()
