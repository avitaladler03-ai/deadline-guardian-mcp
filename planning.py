"""validate_plan rules - pure, deterministic, no I/O (PRD TR-4..TR-6, TR-10).

Checks a proposed Plan against busy time and existing events; returns issues, a
capacity summary and the canonical values every write must use.
"""

from __future__ import annotations

import re
from datetime import datetime, time, timedelta

from calendar_tools import fingerprint, free_windows, parse_local
from plan_model import Plan, canonical, norm, plan_id


def capacity(busy, current: datetime, cutoff: datetime, day_start: str, day_end: str, cap: int,
             done_per_day: dict | None = None) -> int:
    """Free minutes (windows >= 30 min, per-day cap) between now and the buffer cut-off.

    Plan blocks that already exist use up part of their day's cap (done_per_day), so they are
    not counted twice when the caller adds them back as done work."""
    total, day, done_per_day = 0, current.date(), done_per_day or {}
    while day <= cutoff.date():
        ws = max(datetime.combine(day, time.fromisoformat(day_start), current.tzinfo), current)
        we = min(datetime.combine(day, time.fromisoformat(day_end), current.tzinfo), cutoff)
        if ws < we:
            free = sum((e - s).total_seconds() // 60 for s, e in free_windows(busy, ws, we, 30))
            total += min(int(free), max(0, cap - done_per_day.get(day, 0)))
        day += timedelta(days=1)
    return total


def validate(plan: Plan, busy: list, existing: set[str], current: datetime) -> dict:
    pid, issues = plan_id(plan), []

    def add(code, severity, message, block=None):
        issues.append({"code": code, "severity": severity, "block": block, "message": message})

    deadline = parse_local(plan.deadline)
    cutoff = deadline - timedelta(hours=plan.buffer_hours)
    if deadline <= current:
        add("deadline_passed", "error", "The deadline is in the past.")
    if deadline.time() == time(0, 0) and not plan.deadline_confirmed:
        add("midnight_unconfirmed", "error", "Deadline at 00:00 is ambiguous: ask the user (start or end of the day?).")
    canon = canonical(plan, pid)
    spans, per_day, done_per_day, planned, done_minutes = [], {}, {}, 0, 0
    for i, ev in enumerate(canon["events"]):
        s, e = parse_local(ev["start"]), parse_local(ev["end"])
        ev["status"] = "already_exists" if fingerprint(ev["title"], s, e) in existing else "to_create"
        if ev["kind"] == "marker":
            continue
        minutes, idx = int((e - s).total_seconds() // 60), i + 1
        if e <= s:
            add("invalid_block", "error", "Block ends before it starts.", idx)
            continue
        planned += minutes
        per_day[s.date()] = per_day.get(s.date(), 0) + minutes
        if ev["status"] == "already_exists":
            done_minutes += minutes
            done_per_day[s.date()] = done_per_day.get(s.date(), 0) + minutes
            spans.append((s, e, idx))
            continue
        if s < current:
            add("block_in_past", "error", "Block starts in the past.", idx)
        if e > cutoff:
            add("after_buffer_cutoff", "error", f"Block ends after deadline minus {plan.buffer_hours} h buffer.", idx)
        if any(bs < e and s < be for bs, be in busy):
            add("conflict", "error", "Block overlaps busy time in the calendar.", idx)
        if s.time() < time.fromisoformat(plan.day_start) or e.time() > time.fromisoformat(plan.day_end) or s.date() != e.date():
            add("outside_daily_window", "warning", f"Outside {plan.day_start}-{plan.day_end}.", idx)
        if not 60 <= minutes <= 180:
            add("block_length", "warning", "Blocks of 60-180 minutes are recommended.", idx)
        spans.append((s, e, idx))
    spans.sort()
    for (s1, e1, i1), (s2, e2, i2) in zip(spans, spans[1:]):
        if s2 < e1:
            add("blocks_overlap", "error", f"Blocks {i1} and {i2} overlap.", i2)
    for day, minutes in per_day.items():
        if minutes > plan.daily_cap_minutes:
            add("daily_cap_exceeded", "error", f"{minutes} min on {day:%d/%m}; cap is {plan.daily_cap_minutes}.")
    free = capacity(busy, current, cutoff, plan.day_start, plan.day_end, plan.daily_cap_minutes, done_per_day)
    feasible = free + done_minutes >= plan.required_minutes
    if planned < plan.required_minutes and feasible:
        add("insufficient_blocks", "error", f"Planned {planned} of {plan.required_minutes} min; add blocks.")
    if plan.draft and not re.fullmatch(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+", plan.draft.to.strip()):
        add("draft_invalid_recipient", "error", "Draft 'to' must be one explicit email address.")
    if plan.draft:
        missing = [ln for ln in canon["schedule_lines"] if norm(ln) not in norm(plan.draft.body)]
        if missing:
            add("draft_inconsistent", "error", f"Draft body lacks {len(missing)} schedule line(s): {missing[:3]}")
    errors = any(x["severity"] == "error" for x in issues)
    status = "infeasible" if not feasible else "blocked" if errors else "warnings" if issues else "ok"
    return {"plan_id": pid, "status": status, "issues": issues, "canonical": canon,
            "summary": {"required_minutes": plan.required_minutes, "planned_minutes": planned,
                        "shortfall_minutes": max(0, plan.required_minutes - planned),
                        "free_capacity_minutes": free + done_minutes, "deadline": deadline.isoformat(),
                        "buffer_cutoff": cutoff.isoformat(), "days_used": len(per_day),
                        "deadline_source": plan.deadline_source, "effort_source": plan.effort_source}}
