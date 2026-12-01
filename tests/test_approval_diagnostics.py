"""Approval outcomes are reported truthfully and diagnostics stay content-free (D-24, D-25)."""

import asyncio
import json
import os
from pathlib import Path

import pytest
from fakes import FakeCtx

import server

TITLE = "Secret project review"


def create(ctx):
    return asyncio.run(server.create_event(TITLE, "2026-12-02T10:00", "2026-12-02T10:15", "notes", ctx=ctx))


def diag_lines():
    path = Path(os.environ["DG_LOG_DIR"]) / "approval-diagnostics.jsonl"
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


@pytest.mark.parametrize("answer,action", [
    (("cancel", False), "cancel"),
    (("decline", False), "decline"),          # what the desktop app returned automatically (D-26)
    (("accept", False), "accept"),            # accepted the form but did not tick approve
    (("raise", None), "error:RuntimeError"),  # the client failed to answer
])
def test_anything_but_explicit_approval_is_not_approved(google, answer, action):
    _, cal = google
    out = create(FakeCtx(answers=[answer]))
    assert out["status"] == "not_approved" and out["client_action"] == action
    assert out["written"] is False and cal.inserts() == []
    assert "does not prove that the user saw" in out["reason"]


def test_diagnostics_record_metadata_but_no_content(google):
    create(FakeCtx(answers=[("cancel", False)]))
    create(FakeCtx(supports=False))
    first, second = diag_lines()
    assert first["client"] == "fake-client 1.0" and first["capability_declared"] is True
    assert first["action"] == "cancel" and first["outcome"] == "not_approved"
    assert isinstance(first["elapsed_ms"], int)
    assert second["outcome"] == "approval_unavailable" and second["capability_declared"] is False
    raw = (Path(os.environ["DG_LOG_DIR"]) / "approval-diagnostics.jsonl").read_text(encoding="utf-8")
    for leak in (TITLE, "notes", "10:00", "@"):
        assert leak not in raw


def test_explicit_approval_is_logged_and_written(google):
    _, cal = google
    out = create(FakeCtx(answers=[("accept", True)]))
    assert out["status"] == "created" and len(cal.inserts()) == 1
    assert diag_lines()[-1]["outcome"] == "approved"
