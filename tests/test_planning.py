"""Unit tests of the deterministic validate_plan rules (PRD TR-4..TR-6, TR-10)."""

from conftest import NOW, make_plan

import planning
from calendar_tools import fingerprint, parse_local
from plan_model import canonical, plan_id


def run(plan, busy=(), existing=()):
    busy = [(parse_local(s), parse_local(e)) for s, e in busy]
    return planning.validate(plan, busy, set(existing), NOW)


def codes(result):
    return {i["code"] for i in result["issues"]}


def test_valid_plan_is_ok_with_canonical_values():
    r = run(make_plan())
    assert r["status"] == "ok", r["issues"]
    kinds = [e["kind"] for e in r["canonical"]["events"]]
    assert kinds == ["block", "block", "marker"]
    assert r["canonical"]["schedule_lines"] == ["Wed 02/12/2026 18:00-20:00", "Thu 03/12/2026 18:00-20:00"]
    assert r["summary"]["planned_minutes"] == 240 and r["summary"]["shortfall_minutes"] == 0


def test_plan_id_is_deterministic_and_changes_with_any_field():
    assert plan_id(make_plan()) == plan_id(make_plan())
    assert plan_id(make_plan()) != plan_id(make_plan(draft_to="other@example.com"))
    assert plan_id(make_plan()) != plan_id(make_plan(buffer_hours=12))


def test_conflict_with_busy_time_blocks_the_plan():
    r = run(make_plan(), busy=[("2026-12-02T19:00", "2026-12-02T19:30")])
    assert r["status"] == "blocked" and "conflict" in codes(r)


def test_block_after_buffer_cutoff_and_in_past():
    r = run(make_plan(blocks=(("2026-12-08T09:00", "2026-12-08T11:00"), ("2026-12-01T08:00", "2026-12-01T10:00"))))
    assert {"after_buffer_cutoff", "block_in_past"} <= codes(r)


def test_overlapping_blocks_and_daily_cap():
    r = run(make_plan(blocks=(("2026-12-02T09:00", "2026-12-02T12:00"), ("2026-12-02T11:00", "2026-12-02T14:00"))))
    assert {"blocks_overlap", "daily_cap_exceeded"} <= codes(r)


def test_midnight_deadline_needs_user_confirmation():
    unconfirmed = run(make_plan(deadline="2026-12-08T00:00", deadline_confirmed=False))
    confirmed = run(make_plan(deadline="2026-12-08T00:00", deadline_confirmed=True))
    assert unconfirmed["status"] == "blocked" and "midnight_unconfirmed" in codes(unconfirmed)
    assert "midnight_unconfirmed" not in codes(confirmed)


def test_infeasible_when_free_capacity_is_below_effort():
    busy = [("2026-12-01T00:00", "2026-12-07T23:59")]
    r = run(make_plan(required_minutes=600), busy=busy)
    assert r["status"] == "infeasible"
    assert r["summary"]["free_capacity_minutes"] < 600 and r["summary"]["shortfall_minutes"] == 360


def test_too_few_blocks_but_feasible_asks_for_more_blocks():
    r = run(make_plan(required_minutes=480))
    assert r["status"] == "blocked" and "insufficient_blocks" in codes(r)


def test_draft_must_list_every_block_and_have_valid_recipient():
    inconsistent = run(make_plan(body_lines=["Wed 02/12/2026 18:00-20:00"]))
    bad_to = run(make_plan(draft_to="me"))
    assert "draft_inconsistent" in codes(inconsistent)
    assert "draft_invalid_recipient" in codes(bad_to)


def test_existing_events_are_reported_and_not_seen_as_conflicts():
    plan = make_plan()
    events = canonical(plan, plan_id(plan))["events"]
    fps = {fingerprint(e["title"], parse_local(e["start"]), parse_local(e["end"])) for e in events}
    busy = [(e["start"], e["end"]) for e in events if e["kind"] == "block"]
    r = run(plan, busy=busy, existing=fps)
    assert r["status"] == "ok", r["issues"]
    assert {e["status"] for e in r["canonical"]["events"]} == {"already_exists"}


def test_offsets_are_converted_to_israel_time():
    r = run(make_plan(blocks=(("2026-12-02T16:00:00+00:00", "2026-12-02T18:00:00+00:00"),
                              ("2026-12-03T18:00", "2026-12-03T20:00"))))
    assert r["canonical"]["events"][0]["start"] == "2026-12-02T18:00:00+02:00"


def test_past_deadline_and_warnings():
    assert "deadline_passed" in codes(run(make_plan(deadline="2026-11-30T12:00")))
    r = run(make_plan(blocks=(("2026-12-02T07:00", "2026-12-02T07:30"), ("2026-12-03T18:00", "2026-12-03T21:30"))))
    assert {"outside_daily_window", "block_length"} <= codes(r)


def after_writes(plan):
    """Run validate as if every block of the plan had already been created (busy + fingerprints)."""
    events = canonical(plan, plan_id(plan))["events"]
    fps = {fingerprint(e["title"], parse_local(e["start"]), parse_local(e["end"])) for e in events}
    return run(plan, busy=[(e["start"], e["end"]) for e in events if e["kind"] == "block"], existing=fps)


def test_capacity_is_unchanged_after_the_plan_is_written():
    """Regression (D-44): existing blocks used the daily cap twice (E1 live: 960 -> 1320)."""
    plan = make_plan()
    before, after = run(plan), after_writes(plan)
    assert after["summary"]["free_capacity_minutes"] == before["summary"]["free_capacity_minutes"]


def test_resume_stays_infeasible_when_the_daily_cap_limits():
    """Regression (D-44): 3 days x 240 min cap = 720 < 900; a resume must not turn this into 'add blocks'."""
    plan = make_plan(deadline="2026-12-04T23:59", required_minutes=900)
    for r in (run(plan), after_writes(plan)):
        assert r["status"] == "infeasible" and r["summary"]["free_capacity_minutes"] == 720
        assert "insufficient_blocks" not in codes(r)
