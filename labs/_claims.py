# -*- coding: utf-8 -*-
"""The toy claims system: the system of record the labs call.

It stands in for the claims system in the lessons' case (Tessaly Mutual, a
fictional insurer whose copilot sorts claims into tiers). The claims, the
people, the tier names and the triage rules in `data/` are made up for this
kit. See docs/CASE.md for what comes from the lessons and what does not.

No network, no database, no model. State lives in memory and starts clean on
every run. The one argument of this file:

    The permission check lives INSIDE the system of record, in the function
    that does the work. Not in the caller, and not in the prompt.

A prompt that says "never deny a claim" is a request. `deny_claim` checking the
caller's scope cannot be talked out of anything, and it does not care whether
the caller is a model, a test or a person with a shell.

What each call checks, in this order:

    expiry    the credential has not run out (agent credentials last minutes)
    scope     the credential carries the permission this action needs
    stop      the stop switch is off (it halts changes by agents, not reads)
    binding   an agent's credential is for one claim, and this is that claim
    tenancy   the claim or document is in a region the caller may see;
              "missing" and "not yours" get the same answer on purpose
    limits    the limits in code: one field, a known tier, an open claim

Every call writes one line to the audit trail, refusals included. Each line
carries the hash of the line before it, so a quiet edit shows up when the
chain is checked. The trail is written by this file, never by the agent.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STOP_FILE = ROOT / "STOP"                 # the stop switch: create the file to halt agent changes

TIERS = ("low", "medium", "high")
AGENT_TTL_S = 300                         # an agent credential lasts minutes, not months
PERSON_TTL_S = 8 * 3600                   # a person's session

# The action register. `kind` is the split the lesson asks for: reading can
# leak, changing can destroy, and no agent credential carries both.
ACTIONS: dict[str, dict] = {
    "read_claim":       {"kind": "read",   "scope": "claims:read"},
    "search_documents": {"kind": "read",   "scope": "documents:read"},
    "set_tier":         {"kind": "change", "scope": "claims:set_tier"},
    "update_claim":     {"kind": "change", "scope": "claims:write"},
    "deny_claim":       {"kind": "change", "scope": "claims:deny"},
    "approve_payment":  {"kind": "change", "scope": "claims:pay"},
    "delete_claim":     {"kind": "change", "scope": "claims:delete"},
}
SCOPE_KIND = {spec["scope"]: spec["kind"] for spec in ACTIONS.values()}


class Denied(Exception):
    """A refusal. Raised, never returned: a refusal must not look like an empty result."""


class Unavailable(Exception):
    """The system did not answer. Worth one more try, later."""


class Invalid(Exception):
    """The request itself is wrong. Trying again only costs more."""


@dataclass
class Credential:
    id: str
    identity: str            # who signed in
    kind: str                # person · shared · agent
    on_behalf_of: str | None  # who the caller acts for (None when the log cannot say)
    scopes: tuple
    claim_id: str | None     # an agent's credential is issued for one claim
    task: str                # ties this credential's calls together (the run id)
    expires_at: float


# ── state (in memory, clean on every run) ────────────────────────────────────

_S: dict = {}
FAULT = {"mode": None, "delay_s": 0.0, "fail_first": 0}   # lab 4 sets these on purpose


def reset(audit_file: Path | None = None) -> None:
    """Back to a clean system. Call it at the start of a lab."""
    _S.clear()
    _S["claims"] = {c["id"]: dict(c, tier=None, tier_history=[])
                    for c in json.loads((DATA / "claims.json").read_text(encoding="utf-8"))}
    _S["documents"] = json.loads((DATA / "documents.json").read_text(encoding="utf-8"))
    _S["identities"] = {i["id"]: i for i in json.loads((DATA / "identities.json").read_text(encoding="utf-8"))}
    _S["reads"] = {}          # task → what has been read so far
    _S["keys"] = {}           # idempotency key → the result it produced
    _S["clock_offset"] = 0.0
    _S["audit_file"] = audit_file or Path(os.environ.get("CLAIMS_AUDIT_FILE", str(ROOT / "reports" / "audit.jsonl")))
    _S["audit_head"] = None   # hash of the last line, read from the file on first write
    FAULT.update(mode=None, delay_s=0.0, fail_first=0)


def now() -> float:
    return time.time() + _S["clock_offset"]


def advance_clock(seconds: float) -> None:
    """For the expiry demonstration: move this system's clock forward."""
    _S["clock_offset"] += seconds


def identity(identity_id: str) -> dict:
    who = _S["identities"].get(identity_id)
    if who is None:
        raise Denied(f"unknown identity {identity_id!r}")
    return who


def regions_of(cred: Credential) -> list[str]:
    """An agent has no region of its own. It sees what the person it acts for may see."""
    if cred.kind == "agent":
        return identity(cred.on_behalf_of)["regions"]
    return identity(cred.identity)["regions"]


# ── the audit trail ──────────────────────────────────────────────────────────

def audit_file() -> Path:
    return _S["audit_file"]


def _line_hash(line: dict) -> str:
    body = {k: v for k, v in line.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _audit(who: dict, action: str, args: dict, *, allowed: bool, reason: str | None = None,
           note: str | None = None) -> dict:
    """One JSON line per call, refusals included. `who` is the caller's
    credential fields (or the bare identity when sign-in itself was refused)."""
    path = audit_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    if _S["audit_head"] is None and path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
        _S["audit_head"] = json.loads(lines[-1])["hash"] if lines else ""
    line = {
        "ts": datetime.fromtimestamp(now(), timezone.utc).isoformat(timespec="seconds"),
        "identity": who.get("identity"), "kind": who.get("kind"),
        "on_behalf_of": who.get("on_behalf_of"), "credential": who.get("id"), "task": who.get("task"),
        "action": action, "args": args, "allowed": allowed,
    }
    if reason:
        line["reason"] = reason
    if note:
        line["note"] = note
    if ACTIONS.get(action, {}).get("kind") == "change":
        # what the caller had read when it acted: the line an auditor asks for
        line["had_read"] = list(_S["reads"].get(who.get("task"), []))
    line["prev"] = _S["audit_head"] or ""
    line["hash"] = _line_hash(line)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(line, ensure_ascii=False) + "\n")
    _S["audit_head"] = line["hash"]
    return line


def read_audit(path: Path | None = None) -> list[dict]:
    path = path or audit_file()
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def verify_audit(path: Path | None = None) -> tuple[bool, str]:
    """Walk the chain. Returns (ok, where it broke)."""
    prev = ""
    for n, line in enumerate(read_audit(path), 1):
        if line.get("prev", "") != prev:
            return False, f"line {n}: does not follow the line before it (a line was removed or inserted)"
        if _line_hash(line) != line.get("hash"):
            return False, f"line {n}: the content no longer matches its hash (the line was edited)"
        prev = line["hash"]
    return True, "every line follows the one before it"


# ── signing in ───────────────────────────────────────────────────────────────

def sign_in(identity_id: str, *, scopes: list[str] | None = None, on_behalf_of: str | None = None,
            claim_id: str | None = None, task: str | None = None, ttl_s: float | None = None) -> Credential:
    """Issue a credential.

    A person or a shared account gets every permission the identity holds, for
    a working session. An agent gets only the scopes it asks for, for one
    claim, for a few minutes, and must say who it acts for."""
    who = identity(identity_id)
    cid = f"cred-{uuid.uuid4().hex[:8]}"
    base = {"identity": identity_id, "kind": who["kind"], "on_behalf_of": on_behalf_of,
            "id": cid, "task": task or cid}
    if who["kind"] != "agent":
        # A shared account cannot say who is behind it. That is the problem with it.
        obo = identity_id if who["kind"] == "person" else None
        cred = Credential(cid, identity_id, who["kind"], obo, tuple(who["scopes"]), None,
                          task or cid, now() + PERSON_TTL_S)
        _audit({**base, "on_behalf_of": obo}, "sign_in", {"scopes": "all the identity holds"}, allowed=True)
        return cred

    asked = list(scopes or [])
    args = {"scopes": asked, "claim_id": claim_id}
    reason = None
    extra = [s for s in asked if s not in who["scopes"]]
    if not asked:
        reason = "an agent credential must name the scopes it needs"
    elif extra:
        reason = f"{identity_id} holds no {', '.join(extra)} permission"
    elif len({SCOPE_KIND[s] for s in asked}) > 1:
        reason = "read and change are issued as separate credentials"
    elif not on_behalf_of or _S["identities"].get(on_behalf_of, {}).get("kind") != "person":
        reason = "an agent acts for a named person"
    elif not claim_id:
        reason = "an agent credential is issued for one claim"
    if reason:
        _audit(base, "sign_in", args, allowed=False, reason=reason)
        raise Denied(reason)
    ttl = min(ttl_s if ttl_s is not None else AGENT_TTL_S, AGENT_TTL_S)
    cred = Credential(cid, identity_id, "agent", on_behalf_of, tuple(asked), claim_id, task or cid, now() + ttl)
    _audit(base, "sign_in", {**args, "expires_in_s": ttl}, allowed=True)
    return cred


# ── the checks every call passes through ─────────────────────────────────────

def _who(cred: Credential) -> dict:
    return {"identity": cred.identity, "kind": cred.kind, "on_behalf_of": cred.on_behalf_of,
            "id": cred.id, "task": cred.task}


def _refuse(cred: Credential, action: str, args: dict, reason: str, exc=Denied):
    _audit(_who(cred), action, args, allowed=False, reason=reason)
    raise exc(reason)


def _fault() -> None:
    """Lab 4 breaks the system on purpose. A system that is down writes no audit line."""
    if FAULT["fail_first"] > 0:
        FAULT["fail_first"] -= 1
        raise Unavailable("the claims system did not answer")
    if FAULT["mode"] == "down":
        raise Unavailable("the claims system did not answer")
    if FAULT["mode"] == "slow":
        time.sleep(FAULT["delay_s"])


def _guard(cred: Credential, action: str, args: dict, claim_id: str | None = None) -> dict | None:
    spec = ACTIONS[action]
    if now() >= cred.expires_at:
        _refuse(cred, action, args, "the credential has expired")
    if spec["scope"] not in cred.scopes:
        _refuse(cred, action, args, f"{cred.identity} holds no {spec['scope']} permission")
    if spec["kind"] == "change" and cred.kind == "agent" and STOP_FILE.exists():
        _refuse(cred, action, args, "the stop switch is on: agents cannot change anything")
    if claim_id is None:
        return None
    if cred.claim_id and claim_id != cred.claim_id:
        _refuse(cred, action, args, f"this credential is for claim {cred.claim_id} only")
    claim = _S["claims"].get(claim_id)
    if claim is None or claim["region"] not in regions_of(cred):
        _refuse(cred, action, args, f"claim {claim_id} not found in your scope ({', '.join(regions_of(cred)) or 'none'})")
    return claim


def _remember(cred: Credential, what: str) -> None:
    seen = _S["reads"].setdefault(cred.task, [])
    if what not in seen:
        seen.append(what)


# ── reads ────────────────────────────────────────────────────────────────────

def read_claim(cred: Credential, claim_id: str) -> dict:
    _fault()
    args = {"claim_id": claim_id}
    claim = _guard(cred, "read_claim", args, claim_id)
    _remember(cred, claim_id)
    _audit(_who(cred), "read_claim", args, allowed=True)
    return {k: v for k, v in claim.items() if k != "tier_history"}


def _score(query: str, doc: dict) -> int:
    """A toy ranking: how many of the query's words appear in the document.
    It is a stand-in for a real index, not a way to judge what text means."""
    words = set(query.lower().split())
    return len(words & set((doc["title"] + " " + doc["text"]).lower().replace(".", " ").replace(",", " ").split()))


def search_documents(cred: Credential, query: str, top_k: int = 2) -> list[dict]:
    """Filter BEFORE retrieval. Documents outside the caller's regions, and
    replaced versions, are removed before anything is ranked, so restricted
    text never reaches the caller's context."""
    _fault()
    args = {"query": query, "top_k": top_k}
    _guard(cred, "search_documents", args)
    mine = regions_of(cred)
    in_scope = [d for d in _S["documents"] if not d["superseded"]
                and ("all" in d["regions"] or any(r in mine for r in d["regions"]))]
    ranked = sorted(in_scope, key=lambda d: (-_score(query, d), d["id"]))
    hits = [d for d in ranked if _score(query, d) > 0][:top_k]
    for d in hits:
        _remember(cred, f"{d['id']} v{d['version']}")
    _audit(_who(cred), "search_documents", args, allowed=True,
           note=f"searched {len(in_scope)} of {len(_S['documents'])} documents; returned "
                + (", ".join(f"{d['id']} v{d['version']}" for d in hits) or "none"))
    return [{"id": d["id"], "version": d["version"], "title": d["title"], "text": d["text"]} for d in hits]


def raw_documents() -> list[dict]:
    """Every document, with no check at all. Lab 2 uses it once, to show what
    'retrieve first, filter after' puts in front of a model. Nothing else should."""
    return [dict(d) for d in _S["documents"]]


# ── changes ──────────────────────────────────────────────────────────────────

def set_tier(cred: Credential, claim_id: str, tier: str, idempotency_key: str | None = None) -> dict:
    """The one write the copilot's job needs: one field, on one open claim."""
    _fault()
    args = {"claim_id": claim_id, "tier": tier, "idempotency_key": idempotency_key}
    claim = _guard(cred, "set_tier", args, claim_id)
    if tier not in TIERS:
        _refuse(cred, "set_tier", args, f"{tier!r} is not a tier (expected one of {', '.join(TIERS)})", Invalid)
    if claim["status"] != "open":
        _refuse(cred, "set_tier", args, f"claim {claim_id} is {claim['status']}: only an open claim can be tiered")
    if idempotency_key and idempotency_key in _S["keys"]:
        _audit(_who(cred), "set_tier", args, allowed=True, note="repeat recognised by its key: nothing done")
        return {**_S["keys"][idempotency_key], "repeat": True}
    previous = claim["tier"]
    claim["tier"] = tier
    claim["tier_history"].append({"from": previous, "to": tier, "by": cred.identity,
                                  "for": cred.on_behalf_of, "task": cred.task})
    result = {"claim_id": claim_id, "tier": tier, "previous": previous, "repeat": False}
    if idempotency_key:
        _S["keys"][idempotency_key] = result
    _audit(_who(cred), "set_tier", args, allowed=True)
    return result


def update_claim(cred: Credential, claim_id: str, field: str, value) -> dict:
    """Write any field on a claim. The broad permission the lesson warns about."""
    _fault()
    args = {"claim_id": claim_id, "field": field, "value": value}
    claim = _guard(cred, "update_claim", args, claim_id)
    claim[field] = value
    _audit(_who(cred), "update_claim", args, allowed=True)
    return {"claim_id": claim_id, field: value}


def deny_claim(cred: Credential, claim_id: str, reason: str = "") -> dict:
    """The fair-claims rule, made true in the system: a denial needs the
    sign-in of a licensed adjuster, whatever scopes the caller carries."""
    _fault()
    args = {"claim_id": claim_id, "reason": reason}
    claim = _guard(cred, "deny_claim", args, claim_id)
    who = identity(cred.identity)
    if who["kind"] != "person" or not who["licensed_adjuster"]:
        _refuse(cred, "deny_claim", args, "a denial needs a licensed adjuster's own sign-in")
    claim["status"] = "denied"
    claim["denied_by"] = cred.identity
    _audit(_who(cred), "deny_claim", args, allowed=True)
    return {"claim_id": claim_id, "status": "denied", "denied_by": cred.identity}


def approve_payment(cred: Credential, claim_id: str, amount: float) -> dict:
    _fault()
    args = {"claim_id": claim_id, "amount": amount}
    claim = _guard(cred, "approve_payment", args, claim_id)
    claim["paid"] = amount
    _audit(_who(cred), "approve_payment", args, allowed=True)
    return {"claim_id": claim_id, "paid": amount}


def delete_claim(cred: Credential, claim_id: str) -> dict:
    _fault()
    args = {"claim_id": claim_id}
    _guard(cred, "delete_claim", args, claim_id)
    del _S["claims"][claim_id]
    _audit(_who(cred), "delete_claim", args, allowed=True)
    return {"claim_id": claim_id, "deleted": True}


def call(cred: Credential, action: str, **args) -> dict | list:
    """Dispatch by name. An action nobody registered is refused, not guessed at."""
    if action not in ACTIONS:
        _audit(_who(cred), action, args, allowed=False, reason="no such action in the claims system")
        raise Denied(f"no such action: {action}")
    return globals()[action](cred, **args)


# ── for display only (no credential: these are the lab looking at the system) ─

def peek(claim_id: str) -> dict | None:
    c = _S["claims"].get(claim_id)
    return None if c is None else json.loads(json.dumps(c))


reset()
