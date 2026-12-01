"""The Plan the model proposes, its deterministic id and its canonical values (PRD §8.3).

Same plan => same plan_id; any change => new id => new validation and approval.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from calendar_tools import parse_local

Source = Literal["email", "user"]


class Block(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    start: str = Field(description="ISO 8601, Israel time if no offset")
    end: str


class Draft(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    to: str
    subject: str
    body: str = Field(description="Must contain every line of canonical.schedule_lines")


class Plan(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    assignment: str = Field(min_length=1, max_length=120)
    deadline: str = Field(description="ISO 8601 submission deadline, Israel time if no offset")
    deadline_confirmed: bool = Field(False, description="True only after the USER confirmed it")
    deadline_source: Source = "email"
    required_minutes: int = Field(gt=0, le=6000, description="Effort; ask the user, never guess")
    effort_source: Source
    buffer_hours: int = Field(24, ge=0, le=168)
    daily_cap_minutes: int = Field(240, ge=30, le=720)
    day_start: str = "09:00"
    day_end: str = "21:00"
    blocks: tuple[Block, ...] = Field(min_length=1, max_length=20)
    deadline_marker: bool = True
    draft: Draft | None = None


def plan_id(plan: Plan) -> str:
    return "DG-" + hashlib.sha256(plan.model_dump_json().encode()).hexdigest()[:10]


def _line(s: datetime, e: datetime) -> str:
    return f"{s:%a %d/%m/%Y} {s:%H:%M}-{e:%H:%M}"


def norm(text: str) -> str:
    return " ".join((text or "").split())


def canonical(plan: Plan, pid: str) -> dict:
    deadline, n, events = parse_local(plan.deadline), len(plan.blocks), []
    for i, b in enumerate(plan.blocks, 1):
        s, e = parse_local(b.start), parse_local(b.end)
        events.append({"kind": "block", "title": f"{plan.assignment} - work block {i}/{n}",
                       "start": s.isoformat(), "end": e.isoformat(),
                       "description": f"Deadline Guardian {pid}: block {i}/{n}, due {deadline:%d/%m/%Y %H:%M}."})
    if plan.deadline_marker:
        events.append({"kind": "marker", "title": f"DEADLINE: {plan.assignment}",
                       "start": (deadline - timedelta(minutes=15)).isoformat(),
                       "end": deadline.isoformat(), "description": f"Deadline Guardian {pid}: submission deadline."})
    lines = [_line(parse_local(b.start), parse_local(b.end)) for b in plan.blocks]
    return {"events": events, "schedule_lines": lines,
            "draft": plan.draft.model_dump() if plan.draft else None}
