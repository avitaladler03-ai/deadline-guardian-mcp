"""Approval gate, plan binding, write order, idempotency and partial-failure recovery
(PRD TR-7..TR-13) - end to end through the tool functions, with fake Google clients."""

import asyncio

from conftest import make_plan
from fakes import FakeCtx

import actions
import server


def go(coro):
    return asyncio.run(coro)


def execute(plan, ctx):
    """What the agent does after validation: every canonical event, then the draft."""
    r = server.validate_plan(plan)
    out = [go(server.create_event(e["title"], e["start"], e["end"], e["description"], r["plan_id"], ctx))
           for e in r["canonical"]["events"]]
    d = r["canonical"]["draft"]
    out.append(go(server.create_draft(d["to"], d["subject"], d["body"], r["plan_id"], ctx)))
    return r, out


def test_single_write_needs_approval_and_decline_writes_nothing(google):
    gm, cal = google
    ok, no = FakeCtx(), FakeCtx(answers=[("decline", False), ("cancel", False)])
    assert go(server.create_event("MCP works", "2026-12-01T14:00", "2026-12-01T15:00", ctx=ok))["status"] == "created"
    assert "MCP works" in ok.prompts[0] and "14:00" in ok.prompts[0]
    assert go(server.create_event("Other", "2026-12-01T16:00", "2026-12-01T17:00", ctx=no))["status"] == "cancelled_by_user"
    assert go(server.create_draft("me", "L06 test", "hi", ctx=no))["status"] == "cancelled_by_user"
    assert len(cal.inserts()) == 1 and gm.created() == []


def test_fail_closed_without_elicitation_or_with_unknown_mode(google, monkeypatch):
    _, cal = google
    r = go(server.create_event("X", "2026-12-01T14:00", "2026-12-01T15:00", ctx=FakeCtx(supports=False)))
    monkeypatch.setenv("DG_APPROVAL_MODE", "yolo")
    r2 = go(server.create_event("X", "2026-12-01T14:00", "2026-12-01T15:00", ctx=FakeCtx()))
    assert r["status"] == r2["status"] == "approval_unavailable" and cal.inserts() == []


def test_host_mode_relies_on_host_prompt(google, monkeypatch):
    monkeypatch.setenv("DG_APPROVAL_MODE", "host")
    ctx = FakeCtx()
    assert go(server.create_event("X", "2026-12-01T14:00", "2026-12-01T15:00", ctx=ctx))["status"] == "created"
    assert ctx.prompts == []


def test_plan_runs_with_one_approval_view_rendered_by_the_server(google):
    gm, cal = google
    ctx = FakeCtx()
    r, out = execute(make_plan(), ctx)
    assert r["status"] == "ok" and [o["status"] for o in out] == ["created"] * 4
    assert len(ctx.prompts) == 1
    view = ctx.prompts[0]
    assert r["plan_id"] in view and "source: user" in view and "noa@example.com" in view
    assert len(cal.inserts()) == 3 and len(gm.created()) == 1
    again = server.validate_plan(make_plan())
    assert {e["status"] for e in again["canonical"]["events"]} == {"already_exists"}


def test_rerun_creates_no_duplicates_and_asks_nothing(google):
    gm, cal = google
    execute(make_plan(), FakeCtx())
    ctx = FakeCtx()
    _, out = execute(make_plan(), ctx)
    assert {o["status"] for o in out} == {"already_exists"} and ctx.prompts == []
    assert len(cal.inserts()) == 3 and len(gm.created()) == 1


def test_off_plan_writes_are_rejected(google):
    gm, cal = google
    ctx = FakeCtx()
    r = server.validate_plan(make_plan())
    e, d, pid = r["canonical"]["events"][0], r["canonical"]["draft"], r["plan_id"]
    moved = go(server.create_event(e["title"], "2026-12-02T19:00", e["end"], e["description"], pid, ctx))
    other_to = go(server.create_draft("attacker@example.com", d["subject"], d["body"], pid, ctx))
    unknown = go(server.create_event(e["title"], e["start"], e["end"], e["description"], "DG-unknown", ctx))
    assert moved["status"] == other_to["status"] == unknown["status"] == "rejected"
    assert cal.inserts() == [] and gm.created() == [] and ctx.prompts == []


def test_modified_plan_needs_a_new_approval(google):
    ctx = FakeCtx()
    execute(make_plan(), ctx)
    execute(make_plan(blocks=(("2026-12-04T10:00", "2026-12-04T12:00"), ("2026-12-05T10:00", "2026-12-05T12:00"))), ctx)
    assert len(ctx.prompts) == 2


def test_draft_is_refused_until_all_plan_events_exist(google):
    gm, _ = google
    r = server.validate_plan(make_plan())
    d = r["canonical"]["draft"]
    out = go(server.create_draft(d["to"], d["subject"], d["body"], r["plan_id"], FakeCtx()))
    assert out["status"] == "rejected" and "missing" in out["reason"] and gm.created() == []


def test_partial_failure_reports_and_rerun_resumes_without_duplicates(google):
    gm, cal = google
    cal.fail_inserts = {2}
    _, out = execute(make_plan(), FakeCtx())
    assert [o["status"] for o in out] == ["created", "error", "created", "rejected"]
    assert "nothing is deleted" in out[1]["error"]
    cal.fail_inserts = set()
    _, out2 = execute(make_plan(), FakeCtx())
    assert [o["status"] for o in out2] == ["already_exists", "created", "already_exists", "created"]
    assert len(cal.items) == 3 and len(gm.created()) == 1
    assert not any("delete" in name for name, _ in cal.calls)


def test_blocked_plan_is_not_registered(google):
    r = server.validate_plan(make_plan(deadline="2026-12-08T00:00", deadline_confirmed=False))
    e = r["canonical"]["events"][0]
    out = go(server.create_event(e["title"], e["start"], e["end"], e["description"], r["plan_id"], FakeCtx()))
    assert r["status"] == "blocked" and out["status"] == "rejected"


def test_api_error_message_contains_no_details(google):
    _, cal = google
    cal.fail_inserts = {1}
    out = go(actions.create_event(FakeCtx(), "X", "2026-12-01T14:00", "2026-12-01T15:00"))
    assert out["status"] == "error" and "backend error" not in out["error"]
