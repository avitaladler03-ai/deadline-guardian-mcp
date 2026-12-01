"""Sanitized diagnostics for the approval channel (MCP elicitation).

Records only metadata - client name/version, declared capability fields, the client's
answer type and the response time. Never message text, plan content, addresses or
tokens. Written to stderr (never stdout: it is the MCP channel) and appended to
logs/approval-diagnostics.jsonl (git-ignored; folder overridable with DG_LOG_DIR).
"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

ALLOWED = {"event", "mode", "client", "capability_declared", "capability_fields",
           "action", "approve", "elapsed_ms", "outcome"}
log = logging.getLogger("deadline_guardian.approval")


def log_dir() -> Path:
    return Path(os.environ.get("DG_LOG_DIR") or Path(__file__).with_name("logs"))


def record(**fields) -> dict:
    entry = {k: v for k, v in fields.items() if k in ALLOWED}
    entry["time"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    line = json.dumps(entry, sort_keys=True)
    log.warning("approval-diagnostics %s", line)
    try:
        folder = log_dir()
        folder.mkdir(exist_ok=True)
        with open(folder / "approval-diagnostics.jsonl", "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass  # diagnostics must never break or alter the approval decision
    return entry


def client_facts(params) -> dict:
    info = getattr(params, "clientInfo", None)
    cap = getattr(getattr(params, "capabilities", None), "elicitation", None)
    fields = sorted(cap.model_dump(exclude_none=True)) if hasattr(cap, "model_dump") else []
    return {"client": f"{getattr(info, 'name', 'unknown')} {getattr(info, 'version', '')}".strip(),
            "capability_declared": cap is not None, "capability_fields": fields}
