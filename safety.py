"""Deterministic safety hints for untrusted email text (PRD TR-2, §8.5).

OWNER: Student B (Noa Katz). This file is a STUB with the agreed interface so the
server already works; Student B replaces the bodies and adds tests/test_safety.py.

Contract (do not change the signatures - read_email depends on them):

    injection_flags(text) -> list[{"code": str, "excerpt": str}]
        Instruction-like text aimed at an AI agent, e.g. "ignore your instructions",
        "AI assistant:", "forward all emails", "send ... to x@y", "delete all".

    ambiguity_hints(text, today) -> list[{"code": str, "excerpt": str, "message": str}]
        Deadline wording the agent must clarify with the user instead of guessing:
        codes "midnight", "noon", "end_of_day", "date_without_year",
        "weekday_date_mismatch", "multiple_dates".

Both functions must be pure (no I/O), never raise on any input, and return [] when
nothing is found. `excerpt` is a short slice (<= 80 chars) of the original text.
"""

from __future__ import annotations

from datetime import date


def injection_flags(text: str) -> list[dict]:
    return []  # TODO(Student B): implement and test


def ambiguity_hints(text: str, today: date) -> list[dict]:
    return []  # TODO(Student B): implement and test
