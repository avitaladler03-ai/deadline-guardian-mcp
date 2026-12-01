"""Google Calendar operations (time zone Asia/Jerusalem). The API client is passed in,
so tests can use a fake. Deliberately missing: events.update / patch / delete."""

from __future__ import annotations

import hashlib
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

TZ_NAME = "Asia/Jerusalem"
TZ = ZoneInfo(TZ_NAME)


def now() -> datetime:
    return datetime.now(TZ)


def parse_local(value: str) -> datetime:
    """ISO 8601; a value without an offset is Israel time."""
    dt = datetime.fromisoformat(value.strip())
    return dt.replace(tzinfo=TZ) if dt.tzinfo is None else dt.astimezone(TZ)


def fingerprint(title: str, start: datetime, end: datetime) -> str:
    """Identity of an event we create: same title + start + end => same event."""
    key = f"{' '.join(title.split()).lower()}|{start.isoformat()}|{end.isoformat()}"
    return hashlib.sha256(key.encode()).hexdigest()[:32]


def _fmt(ev: dict) -> dict:
    start, end = ev.get("start", {}), ev.get("end", {})
    private = ev.get("extendedProperties", {}).get("private", {})
    out = {"id": ev.get("id", ""), "title": ev.get("summary", "(no title)"),
           "start": start.get("dateTime") or start.get("date", ""),
           "end": end.get("dateTime") or end.get("date", ""), "all_day": "date" in start}
    if private.get("dg_fp"):
        out["dg_fingerprint"] = private["dg_fp"]
    return out  # privacy: no description, attendees, location or links of other events


def list_events(svc, days_ahead: int = 1, current: datetime | None = None) -> list[dict]:
    """events.list from now until the end of day (today + days_ahead)."""
    current = current or now()
    days_ahead = max(0, min(int(days_ahead), 60))
    end = datetime.combine(current.date() + timedelta(days=days_ahead), time(23, 59, 59), TZ)
    resp = svc.events().list(calendarId="primary", timeMin=current.isoformat(),
                             timeMax=end.isoformat(), singleEvents=True, orderBy="startTime",
                             timeZone=TZ_NAME, maxResults=100).execute()
    return [_fmt(e) for e in resp.get("items", []) or []]


def busy_intervals(svc, start: datetime, end: datetime) -> list[tuple[datetime, datetime]]:
    resp = svc.freebusy().query(body={"timeMin": start.isoformat(), "timeMax": end.isoformat(),
                                      "timeZone": TZ_NAME, "items": [{"id": "primary"}]}).execute()
    busy = resp.get("calendars", {}).get("primary", {}).get("busy", [])
    return sorted((parse_local(b["start"]), parse_local(b["end"])) for b in busy)


def free_windows(busy, start: datetime, end: datetime, min_minutes: int) -> list[tuple]:
    """Pure: gaps of at least min_minutes inside [start, end]."""
    free, cursor, need = [], start, timedelta(minutes=min_minutes)
    for b_start, b_end in sorted(busy):
        if b_end <= cursor:
            continue
        if b_start >= end:
            break
        if min(b_start, end) - cursor >= need:
            free.append((cursor, min(b_start, end)))
        cursor = max(cursor, b_end)
    if end - cursor >= need:
        free.append((cursor, end))
    return free


def find_free_slots(svc, date_str: str, duration_minutes: int = 60, day_start: str = "09:00",
                    day_end: str = "17:00", current: datetime | None = None) -> list[dict]:
    if int(duration_minutes) <= 0:
        raise ValueError("duration_minutes must be positive.")
    day = date.fromisoformat(date_str.strip())
    start = datetime.combine(day, time.fromisoformat(day_start), TZ)
    end = datetime.combine(day, time.fromisoformat(day_end), TZ)
    current = current or now()
    start = max(start, current.replace(second=0, microsecond=0))  # never suggest the past
    if start >= end:
        return []
    windows = free_windows(busy_intervals(svc, start, end), start, end, int(duration_minutes))
    return [{"start": s.isoformat(), "end": e.isoformat(),
             "minutes": int((e - s).total_seconds() // 60)} for s, e in windows]


def find_by_fingerprint(svc, fp: str) -> dict | None:
    resp = svc.events().list(calendarId="primary", privateExtendedProperty=f"dg_fp={fp}",
                             maxResults=1, singleEvents=True).execute()
    items = resp.get("items", []) or []
    return _fmt(items[0]) if items else None


def create_event(svc, title: str, start: str, end: str, description: str = "",
                 plan_id: str = "") -> dict:
    """events.insert - idempotent: an identical event we created before is returned."""
    if not title or not title.strip():
        raise ValueError("title is required.")
    s, e = parse_local(start), parse_local(end)
    if e <= s:
        raise ValueError("end must be after start.")
    fp = fingerprint(title, s, e)
    existing = find_by_fingerprint(svc, fp)
    if existing:
        return {**existing, "status": "already_exists"}
    body = {"summary": title.strip(), "description": description or "",
            "start": {"dateTime": s.isoformat(), "timeZone": TZ_NAME},
            "end": {"dateTime": e.isoformat(), "timeZone": TZ_NAME},
            "extendedProperties": {"private": {"dg_fp": fp, "dg_plan": plan_id}}}
    ev = svc.events().insert(calendarId="primary", body=body).execute()
    return {**_fmt(ev), "link": ev.get("htmlLink", ""), "status": "created"}
