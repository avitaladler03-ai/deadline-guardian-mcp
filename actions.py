"""Tool behaviour behind server.py: Google calls + approval + binding + error handling.

Write order for a plan is enforced, not just suggested: the partner draft is accepted
only after every plan event exists (PRD TR-13). Failures never delete anything; a
re-run resumes because every write is idempotent.
"""

from __future__ import annotations

from datetime import timedelta

from googleapiclient.errors import HttpError

import approval
import calendar_tools as cal
import gmail_tools as gm
import planning
from google_auth import calendar_service, gmail_service
from plan_model import Plan, canonical, plan_id


def api_error(exc: HttpError) -> dict:
    code = getattr(getattr(exc, "resp", None), "status", "?")
    return {"status": "error", "written": False,
            "error": f"Google API error {code}. Stop and report; re-running later resumes "
                     "without duplicates (nothing is deleted automatically)."}


def not_approved(action: str) -> dict:
    return {"status": "not_approved", "written": False, "client_action": action,
            "reason": "No explicit approval was received from the user, so nothing was written. "
                      "client_action is what the MCP client returned; it does not prove that the "
                      "user saw or declined a dialog."}


def guarded(call):
    try:
        return call()
    except HttpError as exc:
        return api_error(exc)


def existing_fingerprints(svc, plan: Plan) -> set[str]:
    """One events.list over the plan's time range -> fingerprints of events we created."""
    events = canonical(plan, plan_id(plan))["events"]
    lo = min(cal.parse_local(e["start"]) for e in events) - timedelta(minutes=1)
    hi = max(cal.parse_local(e["end"]) for e in events) + timedelta(minutes=1)
    resp = svc.events().list(calendarId="primary", timeMin=lo.isoformat(), timeMax=hi.isoformat(),
                             singleEvents=True, maxResults=250).execute()
    return {i.get("extendedProperties", {}).get("private", {}).get("dg_fp")
            for i in resp.get("items", []) or []} - {None}


def validate_plan(plan: Plan) -> dict:
    def run():
        svc, now = calendar_service(), cal.now()
        horizon = max(cal.parse_local(plan.deadline), now) + timedelta(minutes=1)
        busy = cal.busy_intervals(svc, now, horizon)
        result = planning.validate(plan, busy, existing_fingerprints(svc, plan), now)
        if result["status"] in ("ok", "warnings"):
            approval.register(result)
            result["next_step"] = ("Show this plan to the user. Then call create_event for each "
                                   "canonical event and finally create_draft, all with this plan_id "
                                   "and the canonical values. The server asks the user to approve.")
        else:
            result["next_step"] = "Not executable. Show the issues to the user and ask how to proceed."
        return result
    return guarded(run)


async def create_event(ctx, title, start, end, description="", plan_id="") -> dict:
    try:
        s, e = cal.parse_local(start), cal.parse_local(end)
        if plan_id:
            approval.match_event(plan_id, title, start, end, description)
        svc = calendar_service()
        existing = cal.find_by_fingerprint(svc, cal.fingerprint(title, s, e))
        if existing:
            return {**existing, "status": "already_exists", "written": False}
        state, action = await (approval.approve_plan(ctx, plan_id) if plan_id else approval.approve(
            ctx, f"Create calendar event?\n{title}\n{s:%a %d/%m/%Y %H:%M} - {e:%H:%M} "
                 f"(Israel time)\n{description}"))
        if state != "approved":
            return not_approved(action)
        return cal.create_event(svc, title, start, end, description, plan_id)
    except approval.PlanMismatch as exc:
        return {"status": "rejected", "written": False, "reason": str(exc)}
    except approval.ApprovalUnavailable as exc:
        return {"status": "approval_unavailable", "written": False, "reason": str(exc)}
    except HttpError as exc:
        return api_error(exc)


async def create_draft(ctx, to, subject, body, plan_id="") -> dict:
    try:
        svc = gmail_service()
        to = gm.resolve_recipient(svc, to)
        if plan_id:
            rec = approval.match_draft(plan_id, to, subject, body)
            csvc = calendar_service()
            missing = [t for t, s, e, _ in rec.events if not cal.find_by_fingerprint(
                csvc, cal.fingerprint(t, cal.parse_local(s), cal.parse_local(e)))]
            if missing:
                return {"status": "rejected", "written": False,
                        "reason": f"{len(missing)} plan event(s) missing; the draft is created last."}
        if gm.find_identical_draft(svc, to, subject, body):
            return {"status": "already_exists", "written": False, "to": to, "subject": subject}
        state, action = await (approval.approve_plan(ctx, plan_id) if plan_id else approval.approve(
            ctx, f"Create Gmail DRAFT (it will NOT be sent)?\nTo: {to}\nSubject: {subject}\n\n{body}"))
        if state != "approved":
            return not_approved(action)
        return gm.create_draft(svc, to, subject, body)
    except approval.PlanMismatch as exc:
        return {"status": "rejected", "written": False, "reason": str(exc)}
    except approval.ApprovalUnavailable as exc:
        return {"status": "approval_unavailable", "written": False, "reason": str(exc)}
    except HttpError as exc:
        return api_error(exc)
