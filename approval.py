"""Human approval gate and immutable plan binding (PRD TR-7, TR-8, §10.4). Fail closed.

DG_APPROVAL_MODE is set by the human at registration (never by the model):
  elicit (default) - the server asks the user via MCP elicitation, rendering the request
                     from its own data; no elicitation support => the write is refused.
  host             - only after real tests proved that the host prompts for every write
                     call (docs/DECISIONS.md); the server then relies on that prompt.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass

from pydantic import BaseModel, Field

import diagnostics
from calendar_tools import parse_local
from plan_model import norm


class Confirm(BaseModel):
    approve: bool = Field(description="Approve exactly what is shown above?")


class ApprovalUnavailable(RuntimeError):
    pass


class PlanMismatch(ValueError):
    pass


@dataclass(frozen=True)
class Record:
    plan_id: str
    events: tuple[tuple[str, str, str, str], ...]  # (title, start, end, description)
    draft: tuple[str, str, str] | None              # (to, subject, body)
    view: str


_RECORDS: dict[str, Record] = {}
_APPROVED: set[str] = set()


def mode() -> str:
    return os.environ.get("DG_APPROVAL_MODE", "elicit").strip().lower()


def render(result: dict) -> str:
    s, c = result["summary"], result["canonical"]
    lines = [f"Deadline Guardian plan {result['plan_id']} (validation: {result['status']})",
             f"Deadline: {s['deadline']} (source: {s['deadline_source']}); "
             f"effort {s['required_minutes']} min (source: {s['effort_source']}); "
             f"buffer cut-off {s['buffer_cutoff']}", "Calendar events to create:"]
    lines += [f"  - {e['title']}: {e['start']} -> {e['end']} [{e['status']}]" for e in c["events"]]
    if c["draft"]:
        d = c["draft"]
        lines += ["Gmail DRAFT (not sent):", f"  To: {d['to']}", f"  Subject: {d['subject']}", d["body"]]
    return "\n".join(lines)


def register(result: dict) -> None:
    """Store a validated plan once; the record can never change afterwards."""
    c = result["canonical"]
    events = tuple((norm(e["title"]), e["start"], e["end"], norm(e["description"])) for e in c["events"])
    draft = c["draft"]
    _RECORDS.setdefault(result["plan_id"], Record(
        result["plan_id"], events,
        (draft["to"].strip().lower(), norm(draft["subject"]), norm(draft["body"])) if draft else None,
        render(result)))


def record(plan_id: str) -> Record:
    if plan_id not in _RECORDS:
        raise PlanMismatch("Unknown plan_id: run validate_plan first (plans are kept per session).")
    return _RECORDS[plan_id]


def match_event(plan_id: str, title: str, start: str, end: str, description: str) -> Record:
    rec = record(plan_id)
    key = (norm(title), parse_local(start).isoformat(), parse_local(end).isoformat(), norm(description))
    if key not in rec.events:
        raise PlanMismatch("This event is not part of the validated plan; use canonical values exactly.")
    return rec


def match_draft(plan_id: str, to: str, subject: str, body: str) -> Record:
    rec = record(plan_id)
    if rec.draft is None or (to.strip().lower(), norm(subject), norm(body)) != rec.draft:
        raise PlanMismatch("Draft differs from the validated plan (recipient, subject or body).")
    return rec


async def approve(ctx, message: str) -> str:
    """('approved' | 'not_approved', client_action); raises ApprovalUnavailable (fail closed).

    Anything other than an explicit accept with approve=true - decline, cancel, an error,
    or an automatic answer by the client - is 'not_approved'. The client's answer type
    is reported as-is; it is never presented as a decision the user made."""
    current = mode()
    if current == "host":
        return "approved", "host_prompt"
    if current != "elicit":
        raise ApprovalUnavailable(f"Unknown DG_APPROVAL_MODE '{current}'; writes are refused.")
    session = getattr(getattr(ctx, "request_context", None), "session", None)
    params = getattr(session, "client_params", None)
    facts = diagnostics.client_facts(params)
    if not facts["capability_declared"]:
        diagnostics.record(event="elicitation", mode=current, outcome="approval_unavailable", **facts)
        raise ApprovalUnavailable("This MCP client cannot ask the user (no elicitation); writes are refused.")
    start = time.monotonic()
    try:
        result = await ctx.elicit(message=message, schema=Confirm)
        action, data = result.action, getattr(result, "data", None)
    except Exception as exc:  # the client failed to answer: never treat as approval
        action, data = f"error:{type(exc).__name__}", None
    accepted = action == "accept" and data is not None and data.approve is True
    outcome = "approved" if accepted else "not_approved"
    diagnostics.record(event="elicitation", mode=current, action=action,
                       approve=None if data is None else bool(data.approve), outcome=outcome,
                       elapsed_ms=int((time.monotonic() - start) * 1000), **facts)
    return outcome, action


async def approve_plan(ctx, plan_id: str) -> tuple[str, str]:
    """One approval per plan; a modified plan has a new id and needs a new approval."""
    if plan_id in _APPROVED:
        return "approved", "already_approved"
    state, action = await approve(ctx, record(plan_id).view)
    if state == "approved":
        _APPROVED.add(plan_id)
    return state, action
