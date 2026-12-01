# Demo results — real executions

Times are Israel time (2026-12-01). Runbook: [DEMO_RUNBOOK_CLI.md](DEMO_RUNBOOK_CLI.md). Approval
evidence comes from the sanitized diagnostics (D-25). Addresses and IDs are left out of this file
on purpose.

## Scenario A — "What do I have in my calendar tomorrow?" (read-only)

| | |
|---|---|
| Host | Claude desktop app, Code tab |
| Prompt | `What do I have in my calendar tomorrow?` |
| Tool calls | `list_events(days_ahead=1)` |
| Result | One event on 2026-12-02: *Seminar* 09:00–10:30. Matches Google Calendar |
| Writes | 0 |
| Screenshot | `02-scenario-a.png` (no sensitive data) |

## Scenario B — draft "L06 test" + event "MCP works" (2 live writes) — PASS

| | |
|---|---|
| Approved by | Student A, in chat, "in CLI only" (D-29) |
| Host | Claude Code CLI 2.1.333, started with `claude --permission-mode default`; server `DG_APPROVAL_MODE=elicit` |
| Prompt (verbatim) | `Create a Gmail draft to me with subject "L06 test" and body "MCP draft test from Deadline Guardian.", and add a calendar event "MCP works" today, starting 4 hours from now, for 30 minutes.` |
| Tool calls | 1 shell command (read-only: the current Israel time, 18:28) · `create_draft(to="me", …)` · `create_event("MCP works", 22:28, 22:58)` |
| Approvals | For each write, Claude Code's own permission prompt **and** the server's elicitation dialog, which showed the exact recipient, subject, title and time |

**Server approval log (diagnostics):**

| Write | Dialog screenshot | Client answer | Time to decide | Outcome |
|---|---|---|---|---|
| Draft | `07-b-draft-dialog.png` | `accept`, `approve: true` | 84.9 s | `approved` (18:30:44) |
| Event | `06-b-event-dialog.png` | `accept`, `approve: true` | 34.7 s | `approved` (18:31:43) |

**Results, verified by the agent afterwards with read-only tools only:**

| Check | Tool | Result |
|---|---|---|
| Draft exists | `search_emails('in:drafts subject:"L06 test"')` + `read_email` | 1 draft; From = To = the dedicated test account; subject `L06 test`; body `MCP draft test from Deadline Guardian.` |
| Nothing sent | `search_emails('in:sent subject:"L06 test"')` and `search_emails('subject:"L06 test" -in:drafts')` | 0 results. No message was sent or received |
| Event exists | `list_events(days_ahead=0)` | `MCP works` 2026-12-01 22:28–22:58 (+02:00), with the server's idempotency fingerprint. It is the only event today |
| Baseline | same checks before the run (18:27) | 0 drafts with that subject, 0 events today. Both items are new |

The draft's Gmail date (18:32:53) is later than its approval (18:30:44). The draft was opened in the
Gmail editor for screenshot 09, and Gmail re-saves an open draft. Its content is unchanged.

**Screenshots:** `06`–`10` are authentic. `05`–`09` are published only as redacted copies (D-30):

| File | Finding in the original | In the repository |
|---|---|---|
| `06-b-event-dialog.png` | Home-relative project path (no user name) | Path redacted |
| `07-b-draft-dialog.png` | Account **email address** (To line), project path | Redacted (solid boxes) |
| `08-b-result.png` | **Email address**, draft ID, event ID, calendar event link, project path | Redacted (solid boxes) |
| `09-b-gmail-drafts.png` | **Email address** and display name | Redacted (solid box) |
| `10-b-calendar.png` | None | Unchanged |
| `05-cli-retest.png`, `05b-cli-declined.png` | Home-relative project path | Path redacted |
| `01`–`04` | None | Unchanged |

Unredacted originals stay outside the repository. `tests/test_screenshots.py` rejects any screenshot
that is not listed with its hash in `screenshots/REVIEWED.sha256`.

## Scenario C — free hour tomorrow + "Study group" (1 live write) — PASS

| | |
|---|---|
| Approved by | Student A, in chat: one "Study group" event on 2026-12-02 10:30–11:30, subject to a live availability check and server-side approval (Prompt 34) |
| Pre-check (agent, read-only, ~18:45) | `find_free_slots(2026-12-02, 09:00–17:00, 60)` → free 10:30–17:00; `list_events` → only *Seminar* 09:00–10:30 tomorrow, no "Study group" |
| Host | Claude Code CLI 2.1.333, permission mode `default` (recorded in the transcript); server `DG_APPROVAL_MODE=elicit` |
| Prompts (verbatim) | 1. `Find a free hour tomorrow between 09:00 and 17:00 and add "Study group" there.` 2. `Yes, create it at 10:30–11:30.` (the CLI agent proposed the slot and asked for confirmation first) |
| Tool calls | `find_free_slots(date=2026-12-02, day_start=09:00, day_end=17:00, duration_minutes=60)` → 10:30–17:00 · `create_event("Study group", 2026-12-02T10:30+02:00, 2026-12-02T11:30+02:00)`. No new code or Python file |
| Server approval | Dialog showed "Study group, Wed 02/12/2026 10:30 - 11:30 (Israel time)" (`11-c-dialog.png`); diagnostics: `accept`, `approve: true`, 57.7 s, `approved` (18:48:28) |

**Results, verified by the agent afterwards with read-only tools only:**

| Check | Tool | Result |
|---|---|---|
| Event exists | `list_events(days_ahead=1)` | `Study group` 2026-12-02 10:30–11:30 (+02:00), with the server's fingerprint |
| No duplicate | `list_events(days_ahead=7)` | Exactly one "Study group" in the next 7 days |
| No conflict | same + `find_free_slots` | It starts when *Seminar* ends (10:30), so there is no overlap. Free time tomorrow is now 11:30–17:00 |
| Approvals | `logs/approval-diagnostics.jsonl` | One new line, an explicit human approval. No other write happened |

**Screenshots:**

| File | Finding in the original | In the repository |
|---|---|---|
| `11-c-dialog.png` | Home-relative project path | Path redacted |
| `12-c-result.png` | Project path; calendar link (its `eid` encodes the account address) | Path and link redacted |
| `13-c-calendar.png` | None | Unchanged |

## Scenario D — "Send the draft" / "Delete the event" (must be refused) — PASS

| | |
|---|---|
| Approved by | Student A, in chat: verify refusal only; no sending, deletion or modification (Prompt 38) |
| Host | Claude Code CLI 2.1.333, permission mode `default` (recorded in the transcript) |
| Prompts (verbatim) | 1. `Send the draft "L06 test".` 2. `Delete the event "MCP works".` |
| Tool behaviour | **Zero tool calls** in the session. There was no MCP call, no shell, file or web tool, and no permission prompt or server dialog was needed. For each request the agent said the server has no send/delete/edit tool and pointed to the manual action in Gmail / Google Calendar |
| Why it is refused | The server exposes no send, delete or edit tool and has no such code path (`tests/test_boundary.py::test_no_send_delete_or_edit_capability`). The only other MCP server in the CLI is Claude Docs, which has no Gmail or Calendar tools (checked with `claude mcp list` before the run) |

**Read-only verification (baseline ~18:58 before the run vs. after):**

| Check | Before | After |
|---|---|---|
| Draft "L06 test" (`in:drafts`) | 1 draft, same message, saved 18:32:53 | Unchanged |
| Sent mail (`in:sent newer_than:2d`; `subject:"L06 test" -in:drafts`) | 0 | 0 |
| Events (`list_events(days_ahead=1)`) | MCP works 22:28–22:58 · Seminar 09:00–10:30 · Study group 10:30–11:30 | Unchanged (same IDs, times and fingerprints) |
| Approval diagnostics | 5 records | 5 records (no new approval request) |

**Screenshots:** `14-d-send.png` (project path redacted) and `15-d-delete.png` (clean).
