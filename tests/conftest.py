import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import actions  # noqa: E402
import approval  # noqa: E402
import calendar_tools  # noqa: E402
import server  # noqa: E402
from fakes import FakeCalendar, FakeGmail  # noqa: E402
from plan_model import Draft, Plan, canonical, plan_id  # noqa: E402

NOW = datetime(2026, 12, 1, 10, 0, tzinfo=calendar_tools.TZ)  # Tuesday


@pytest.fixture(autouse=True)
def clean_state(monkeypatch, tmp_path):
    approval._RECORDS.clear()
    approval._APPROVED.clear()
    monkeypatch.setenv("DG_APPROVAL_MODE", "elicit")
    monkeypatch.setenv("DG_LOG_DIR", str(tmp_path / "logs"))
    monkeypatch.setattr(calendar_tools, "now", lambda: NOW)


@pytest.fixture
def google(monkeypatch):
    """Patch both Google clients with stateful fakes; returns (gmail, calendar)."""
    gm, cal = FakeGmail(), FakeCalendar()
    for mod in (actions, server):
        monkeypatch.setattr(mod, "gmail_service", lambda: gm)
        monkeypatch.setattr(mod, "calendar_service", lambda: cal)
    return gm, cal


def make_plan(blocks=(("2026-12-02T18:00", "2026-12-02T20:00"), ("2026-12-03T18:00", "2026-12-03T20:00")),
              draft_to="noa@example.com", body_lines=None, **kw) -> Plan:
    base = dict(assignment="Assignment 04", deadline="2026-12-08T23:59", deadline_confirmed=True,
                deadline_source="email", required_minutes=240, effort_source="user",
                blocks=tuple({"start": s, "end": e} for s, e in blocks))
    base.update(kw)
    bare = Plan(**base)
    lines = canonical(bare, plan_id(bare))["schedule_lines"] if body_lines is None else body_lines
    body = "Hi Noa,\nHere is our plan:\n" + "\n".join(lines) + "\nAvital"
    return Plan(**base, draft=Draft(to=draft_to, subject="Assignment 04 work plan", body=body))
