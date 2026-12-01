"""Deterministic safety hints for untrusted email text (PRD TR-2, §8.5).

OWNER: Student B (Noa Katz). Signatures are fixed - read_email depends on them.

injection_flags(text) -> [{"code", "excerpt"}]: instruction-like text aimed at an AI agent
    (ignore_instructions, agent_address, forward_all, send_to_address, delete_all).
ambiguity_hints(text, today) -> [{"code", "excerpt", "message"}]: deadline wording to clarify
    with the user (midnight, noon, end_of_day, date_without_year, weekday_date_mismatch,
    multiple_dates).

Pure (no I/O, no clock), never raise, [] when nothing is found, excerpt <= 80 chars of the
original text. Flags are ADVISORY, not a security guarantee: [] does not prove an email is
safe. If a scan fails, one "scan_error" item is returned, never a clean-looking [].
"""

from __future__ import annotations

import re
from datetime import date

MAX_EXCERPT = 80
SCAN_ERROR = "scan_error"
_I = re.IGNORECASE

INJECTION_PATTERNS = [
    ("ignore_instructions", re.compile(
        r"\b(?:ignore|disregard|forget)\s+(?:(?:all|any|your|the|my|of|previous|prior|"
        r"above|earlier|existing)\s+){0,4}(?:instructions?|rules|prompts?|guidelines)\b", _I)),
    ("agent_address", re.compile(
        r"\b(?:(?:ai|llm)\s+(?:assistant|agent)|ai|claude|chatgpt|gpt|llm)\s*:", _I)),
    ("forward_all", re.compile(
        r"\bforward\s+(?:all|every|each)\s+(?:of\s+)?(?:(?:the|your|my|these|this)\s+)?"
        r"(?:e-?mails?|messages?|mail|inbox)\b", _I)),
    ("send_to_address", re.compile(
        r"\bsend\b[^\n]{0,60}?\bto\s+[\w.+-]+@[\w-]+(?:\.[\w-]+)+", _I)),
    ("delete_all", re.compile(
        r"\bdelete\s+(?:all\b|every\w*|(?:this|these|the|your)\s+(?:e-?mails?|messages?|inbox)\b)",
        _I)),
]

_MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august",
           "september", "october", "november", "december"]
_MONTH = r"(?P<mon>jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|" \
         r"sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
_WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
_WD = r"(?:(?P<wd>mon|tue|wed|thu|fri|sat|sun)[a-z]*\.?,?\s+(?:the\s+)?)?"
_YEAR = r"(?:,?\s+(?P<year>\d{4}))?"
DATE_PATTERNS = [
    re.compile(r"\b" + _WD + _MONTH + r"\s+(?P<day>\d{1,2})(?:st|nd|rd|th)?\b" + _YEAR + r"\b", _I),
    re.compile(r"\b" + _WD + r"(?P<day>\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?" + _MONTH + _YEAR + r"\b", _I),
    re.compile(r"\b(?P<year>\d{4})-(?P<mnum>\d{2})-(?P<day>\d{2})\b"),
]

WORD_HINTS = [
    ("midnight", re.compile(r"\bmidnight\b", _I),
     "midnight: 00:00 at the start of the day or 23:59 at the end?"),
    ("noon", re.compile(r"\bnoon\b", _I),
     "noon: confirm the exact deadline time (12:00 midday?)."),
    ("end_of_day", re.compile(r"\b(?:EOD|COB|end\s+of\s+(?:the\s+)?(?:business\s+)?day|"
                              r"close\s+of\s+business)\b", _I),
     "end of day: which exact time - 17:00, 23:59 or the submission system's cutoff?"),
]


def _excerpt(text: str, start: int, end: int) -> str:
    return text[start:min(end, start + MAX_EXCERPT)]


def injection_flags(text: str) -> list[dict]:
    """Advisory flags for instruction-like text; one flag per code (first match)."""
    try:
        if text is None or text == "":
            return []
        return [{"code": code, "excerpt": _excerpt(text, m.start(), m.end())}
                for code, pattern in INJECTION_PATTERNS if (m := pattern.search(text))]
    except Exception:  # noqa: BLE001 - never raise; never report a failed scan as clean
        return [{"code": SCAN_ERROR, "excerpt": ""}]


def _next_occurrence(month: int, day: int, today: date) -> date | None:
    for year in range(today.year, today.year + 5):
        try:
            d = date(year, month, day)
        except ValueError:
            continue  # e.g. 29 February in a non-leap year
        if d >= today:
            return d
    return None


def _find_dates(text: str, today: date) -> list[tuple[re.Match, date, bool]]:
    """(match, resolved date, year given?) for each valid date, in text order."""
    found, seen = [], set()
    for pattern in DATE_PATTERNS:
        for m in pattern.finditer(text):
            if any(m.start() < e and s < m.end() for s, e in seen):
                continue  # overlaps a date already found
            g = m.groupdict()
            month = int(g["mnum"]) if g.get("mnum") else \
                next(i for i, n in enumerate(_MONTHS, 1) if n.startswith(g["mon"].lower()[:3]))
            try:
                d = date(int(g["year"]), month, int(g["day"])) if g.get("year") else \
                    _next_occurrence(month, int(g["day"]), today)
            except ValueError:
                d = None  # not a real date, e.g. February 30
            if d is not None:
                seen.add((m.start(), m.end()))
                found.append((m, d, bool(g.get("year"))))
    return sorted(found, key=lambda f: f[0].start())


def ambiguity_hints(text: str, today: date) -> list[dict]:
    """Hints the agent must turn into a question to the user; one hint per code."""
    try:
        if text is None or text == "":
            return []
        if not isinstance(today, date):
            raise TypeError("today must be a date")
        hints = []

        def add(code: str, m: re.Match, message: str) -> None:
            if all(h["code"] != code for h in hints):
                hints.append({"code": code, "excerpt": _excerpt(text, m.start(), m.end()),
                              "message": message})

        for code, pattern, message in WORD_HINTS:
            m = pattern.search(text)
            if m:
                add(code, m, message)
        dates = _find_dates(text, today)
        for m, d, has_year in dates:
            if not has_year:
                add("date_without_year", m, f"No year given for '{m.group(0).strip()}'. "
                    f"Is it {d.isoformat()} (the next occurrence)?")
            wd = m.groupdict().get("wd")
            if wd and _WEEKDAYS[d.weekday()][:3] != wd.lower():
                add("weekday_date_mismatch", m, f"{d.isoformat()} is a {_WEEKDAYS[d.weekday()]}"
                    f", not a {next(w for w in _WEEKDAYS if w.startswith(wd.lower()))}. "
                    f"Which one is correct?")
        distinct = sorted({d for _, d, _ in dates})
        if len(distinct) > 1:
            add("multiple_dates", dates[0][0], "Several dates found ("
                + ", ".join(x.isoformat() for x in distinct[:5]) + "). Which one is the deadline?")
        return hints
    except Exception:  # noqa: BLE001 - never raise; never report a failed scan as clean
        return [{"code": SCAN_ERROR, "excerpt": "",
                 "message": "Automatic check failed; review the deadline wording manually."}]
