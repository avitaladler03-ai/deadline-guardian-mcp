"""Gmail/Calendar operations against fakes: API mapping, time zone, idempotency, privacy."""

import base64
from email import message_from_bytes
from email.policy import default

from fakes import FakeCalendar, FakeGmail, b64

import calendar_tools as cal
import gmail_tools as gm


def test_create_event_is_idempotent_and_uses_israel_time():
    c = FakeCalendar()
    first = cal.create_event(c, "MCP works", "2026-12-01T18:30", "2026-12-01T19:30", plan_id="")
    second = cal.create_event(c, " MCP  works ", "2026-12-01T18:30", "2026-12-01T19:30")
    body = c.inserts()[0]
    assert first["status"] == "created" and second["status"] == "already_exists"
    assert len(c.inserts()) == 1
    assert body["start"] == {"dateTime": "2026-12-01T18:30:00+02:00", "timeZone": "Asia/Jerusalem"}
    assert body["extendedProperties"]["private"]["dg_fp"] == first["dg_fingerprint"]


def test_list_events_returns_only_whitelisted_fields():
    c = FakeCalendar()
    c.items.append({"id": "e1", "summary": "Seminar", "description": "private notes",
                    "attendees": [{"email": "x@y.com"}], "location": "Room 3",
                    "start": {"dateTime": "2026-12-02T09:00:00+02:00"},
                    "end": {"dateTime": "2026-12-02T10:00:00+02:00"}, "extendedProperties": {"private": {}}})
    [ev] = cal.list_events(c, 1)
    assert set(ev) == {"id", "title", "start", "end", "all_day"}


def test_find_free_slots_skips_past_and_busy_time():
    c = FakeCalendar(busy=[("2026-12-01T12:00:00+02:00", "2026-12-01T13:00:00+02:00")])
    slots = cal.find_free_slots(c, "2026-12-01", 60)   # now = 10:00 (conftest)
    assert [(s["start"][11:16], s["end"][11:16]) for s in slots] == [("10:00", "12:00"), ("13:00", "17:00")]


def test_create_draft_resolves_me_and_is_idempotent():
    g = FakeGmail()
    a = gm.create_draft(g, "me", "L06 test", "Hello")
    b = gm.create_draft(g, "student@example.com", "L06 test", "Hello")
    c = gm.create_draft(g, "me", "L06 test", "Different body")
    raw = g.created()[0][1]["message"]["raw"]
    msg = message_from_bytes(base64.urlsafe_b64decode(raw + "=="), policy=default)
    assert (a["status"], b["status"], c["status"]) == ("created", "already_exists", "created")
    assert msg["To"] == "student@example.com" and len(g.created()) == 2


def test_create_draft_rejects_invalid_recipients():
    for bad in ("", "a@b.com, c@d.com", "not-an-address"):
        try:
            gm.create_draft(FakeGmail(), bad, "s", "b")
            raise AssertionError(bad)
        except ValueError:
            pass


def test_read_email_marks_untrusted_and_truncates():
    body = "x" * (gm.MAX_BODY + 5)
    g = FakeGmail({"m1": {"id": "m1", "payload": {"mimeType": "text/plain", "headers": [
        {"name": "Subject", "value": "Assignment 04"}], "body": {"data": b64(body)}}}})
    out = gm.read_email(g, "m1")
    assert out["body"].endswith("[...truncated]") and "untrusted" in out["untrusted_notice"]
    assert isinstance(out["injection_flags"], list) and isinstance(out["ambiguity_hints"], list)


def test_html_only_email_is_stripped_and_search_is_clamped():
    payload = {"mimeType": "text/html", "body": {"data": b64("<style>x{}</style><b>Due</b> &amp; soon")}}
    assert gm.extract_body(payload) == "Due & soon"
    g = FakeGmail({f"m{i}": {"id": f"m{i}", "payload": {"headers": []}} for i in range(30)})
    assert len(gm.search_emails(g, "x", 500)) == 25 and g.calls[0] == ("messages.list", 25)
