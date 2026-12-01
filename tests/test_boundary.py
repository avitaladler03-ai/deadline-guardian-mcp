"""The safety boundary and lecturer constraints (PRD CR-2, CR-3, CR-6, CR-7, NFR-3)."""

import asyncio
import inspect
import re
from datetime import date
from pathlib import Path

import safety
import server

ROOT = Path(__file__).resolve().parents[1]
SERVER_MODULES = ["server.py", "actions.py", "approval.py", "planning.py", "plan_model.py",
                  "calendar_tools.py", "gmail_tools.py", "google_auth.py", "safety.py", "diagnostics.py"]
CLASSROOM = {  # name -> classroom parameters in order, with classroom defaults
    "search_emails": [("query", None), ("max_results", 10)],
    "read_email": [("message_id", None)],
    "create_draft": [("to", None), ("subject", None), ("body", None)],
    "list_events": [("days_ahead", 1)],
    "find_free_slots": [("date", None), ("duration_minutes", 60)],
    "create_event": [("title", None), ("start", None), ("end", None), ("description", "")],
}


def tools():
    return {t.name: t for t in asyncio.run(server.mcp.list_tools())}


def test_exactly_seven_tools():
    assert set(tools()) == set(CLASSROOM) | {"validate_plan"}


def test_classroom_signatures_are_unchanged_prefixes():
    for name, expected in CLASSROOM.items():
        params = list(inspect.signature(getattr(server, name)).parameters.values())
        got = [(p.name, None if p.default is inspect.Parameter.empty else p.default) for p in params]
        assert got[: len(expected)] == expected, name


def test_descriptions_are_clear():
    t = tools()
    assert all(len(x.description) > 60 for x in t.values())
    assert "does not send" in t["create_draft"].description.lower()
    assert "read-only" in t["validate_plan"].description.lower()


def test_no_send_delete_or_edit_capability():
    assert not any(re.search(r"send|delete|trash|remove|forward|update|edit", n) for n in tools())
    for name in SERVER_MODULES:
        src = (ROOT / name).read_text(encoding="utf-8")
        assert not re.search(r"\.(send|delete|trash|untrash|batchDelete|update|patch|move)\(", src), name


def test_stdout_is_reserved_for_mcp():
    for name in SERVER_MODULES:
        assert not re.search(r"(?<![\w.])print\(", (ROOT / name).read_text(encoding="utf-8")), name


def test_every_python_file_is_under_150_lines():
    for path in list(ROOT.glob("*.py")) + list((ROOT / "tests").glob("*.py")):
        assert len(path.read_text(encoding="utf-8").splitlines()) < 150, path.name


def test_gitignore_protects_secrets_and_course_material():
    text = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for entry in ("token.json", "client_secret*.json", "credentials.json", ".env", ".venv/", "*.pdf"):
        assert entry in text, entry


def test_prompt_template_encodes_the_rules():
    prompts = asyncio.run(server.mcp.list_prompts())
    assert [p.name for p in prompts] == ["deadline_guardian"]
    text = server.deadline_guardian()
    for rule in ("Never invent", "untrusted", "validate_plan", "Never delete", "Nothing is ever sent"):
        assert rule in text, rule


def test_safety_contract_used_by_read_email():
    assert isinstance(safety.injection_flags("anything"), list)
    assert isinstance(safety.ambiguity_hints("anything", date(2026, 12, 1)), list)
