# -*- coding: utf-8 -*-
"""Lab 0 — DOES IT WORK?

Modern AI Pro · Level 6b · run this before the first session

Four checks, one command, and the fix printed next to anything that fails:

    1  Python and the install   the version, and the three packages the labs import
    2  The kit's files          the toy claims system loads; the frozen set matches its hash
    3  The offline path         one claim through the copilot with a canned answer (no network)
    4  Your key                 what .env loaded, then one tiny call to the class model

    python labs/lab_0_setup.py             all four
    python labs/lab_0_setup.py --offline   the first three (no key needed)

Nothing here is a lesson. It exists so a broken laptop is found before the
weekend, not in the middle of a session.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
ROOT = Path(__file__).resolve().parent.parent
ROWS: list[tuple[str, bool]] = []


def row(name: str, ok: bool, detail: str = "") -> bool:
    ROWS.append((name, ok))
    mark = "\033[32m✓\033[0m" if ok else "\033[31m✗\033[0m"
    print(f"  {mark} {name}" + (f"  ·  {detail}" if detail else ""))
    return ok


def check_python() -> bool:
    v = sys.version_info
    ok = row("Python 3.10 or newer", (v.major, v.minor) >= (3, 10), f"{v.major}.{v.minor}.{v.micro}"
             + ("" if (v.major, v.minor) >= (3, 10) else "  → install a newer Python from python.org"))
    missing = []
    for mod in ("openai", "dotenv", "rich"):
        try:
            __import__(mod)
        except ImportError:
            missing.append(mod)
    return row("packages installed", not missing, "openai · python-dotenv · rich" if not missing else
               f"missing {', '.join(missing)}  → activate the venv, then: pip install -r requirements.txt") and ok


def check_files() -> bool:
    try:
        import _claims as C
        import lab_3_trace_and_gate as L3
        C.reset(audit_file=ROOT / "reports" / "lab0-audit.jsonl")
        n = len(C._S["claims"])
        ok = row("the toy claims system loads", n > 0, f"{n} claims · {len(C._S['identities'])} identities · "
                                                       f"{len(C._S['documents'])} documents")
        frozen, actual, _ = L3.check_freeze()
        return row("the frozen set matches its hash", frozen, f"sha256 {actual[:16]}…" if frozen else
                   "golden/cases.jsonl was edited  → git checkout golden/ (or see FAQ: re-freezing)") and ok
    except Exception as e:  # noqa: BLE001 — the message is the diagnosis
        return row("the kit's files load", False, f"{type(e).__name__}: {e}  → git pull, then pip install -r requirements.txt")


def check_offline() -> bool:
    try:
        import _claims as C
        import _copilot as A
        from _kit import set_trace_file
        set_trace_file(ROOT / "reports" / "lab0-traces.jsonl")
        C.reset(audit_file=ROOT / "reports" / "lab0-audit.jsonl")
        r = A.run_claim(A.canned_client(), "CL-1001", "adjuster.maya")
        return row("one claim through the copilot, offline", r["outcome"] == "written" and r["tier"] == "low",
                   f"canned answer → tier {r['tier']} written · run {r['run']}")
    except Exception as e:  # noqa: BLE001
        return row("one claim through the copilot, offline", False, f"{type(e).__name__}: {e}")


def check_key() -> bool:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    key = (os.environ.get("OPENAI_API_KEY", "") or os.environ.get("MAI_API_KEY", "")).strip()
    base = os.environ.get("OPENAI_BASE_URL", "").strip()
    where = "your practice key is in your welcome email; replace it on the Practice page at study.modernaipro.com/practice"
    if not key or key.startswith("paste-your"):
        return row("key in .env", False, f"no key loaded  → cp .env.example .env and paste the key ({where})")
    kind = "a mai_ key" if key.startswith("mai_") else "not a mai_ key"
    if key.startswith("mai_") and not base:
        return row("key and base URL travel together", False,
                   "a mai_ key is loaded but OPENAI_BASE_URL is empty  → restore that line from .env.example")
    if not key.startswith("mai_"):
        return row("key in .env", False, f"the key loaded is {kind}  → the labs run on the class proxy with your mai_ key ({where})")
    row("key in .env", True, f"{kind}, {len(key)} characters · base {base}")       # never print the key itself
    try:
        from openai import OpenAI
        os.environ["OPENAI_API_KEY"] = key
        r = OpenAI().chat.completions.create(model="mai", max_tokens=5,
                                             messages=[{"role": "user", "content": "Reply with the single word OK."}])
        return row("one call to the class model", True,
                   f"it said {(r.choices[0].message.content or '').strip()!r} · {r.usage.total_tokens} tokens")
    except Exception as e:  # noqa: BLE001 — the message is the diagnosis
        msg = str(e)
        hint = f"  → check the key was pasted whole and the base URL line is present; {where}" if "401" in msg else ""
        return row("one call to the class model", False, msg[:140] + hint)


def main() -> int:
    ap = argparse.ArgumentParser(description="Lab 0: setup check.")
    ap.add_argument("--offline", action="store_true", help="skip the key check (no network)")
    a = ap.parse_args()
    os.chdir(ROOT)
    print("\nSolutions Architect kit · setup check\n")
    ok = check_python()
    ok = check_files() and ok
    ok = check_offline() and ok
    if not a.offline:
        ok = check_key() and ok
    print()
    if ok:
        tail = "The key was not checked (--offline)." if a.offline else "You are set."
        print(f"  \033[32mAll checks pass.\033[0m {tail} Next: python labs/lab_1_capacity_cost.py examples/tessaly.json\n")
        return 0
    print("  \033[31mTo fix:\033[0m " + " · ".join(n for n, k in ROWS if not k))
    print("  Each line above says what to do. Still stuck? Read FAQ.md.\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
