# Elicitation tests — Claude desktop app vs. Claude Code CLI (2026-12-01)

**Question (P-02):** Can the `gmail-calendar` server ask the human for approval through MCP
elicitation in the host we use for the demos? The answer decides how the remaining demos are run
(D-26, D-27).

**Setup:** server registered at local scope with `DG_APPROVAL_MODE=elicit` (checked with
`claude mcp get gmail-calendar`). Each probe was a single non-plan `create_event` request for
tomorrow (2026-12-02). Times are Israel time.

## Results

| # | Time | Host | Dialog shown? | Client answer (diagnostics) | Response time | Server result | Written | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | 18:08 | Claude desktop app, Code tab | No | not recorded (diagnostics were added after this probe) | — | `cancelled_by_user` (old label, see D-24) | No | `screenshots/03-elicitation-probe.png` |
| 2 | 18:13 | Claude desktop app, Code tab (client reports `claude-code 2.1.330`) | **No** | `decline`, `approve: null` | **43 ms** | `not_approved` | No | `screenshots/04-desktop-retest.png`; log line 1 |
| 3 | 18:19 | Claude Code CLI 2.1.332 (Auto mode shown at start-up) | **Yes:** "MCP server "gmail-calendar" requests your input", with the exact title, date and time, an *Approve* checkbox and Accept / Decline | `decline` (Student A selected Decline) | 254 s | `not_approved` | No | `screenshots/05-cli-retest.png`, `screenshots/05b-cli-declined.png`; log line 2 |

Both clients declared the elicitation capability (`form`, `url`). In the desktop app, the 43 ms
answer with no dialog shows that the client declined automatically. No human made that decision.
In the CLI, the 254 s answer matches the manual decline.

## Verification that nothing was written

- `list_events(days_ahead=2)` after all probes (2026-12-01, ~18:25) returned only the existing
  *Seminar* (2026-12-02 09:00–10:30). None of "Elicitation probe", "Elicitation probe desktop" or
  "Elicitation probe CLI" exists.
- Every diagnostics line has `outcome: not_approved`. The server creates an event only after
  `approved` (`actions.py`).
- Automated tests (47 passed) cover decline, cancel, an unticked box, a client error and a missing
  capability. All of them write nothing, and the diagnostics contain no event content.

## Conclusions

1. **CLI:** elicitation works. The server shows its own approval text and the human decides.
   The CLI's Auto permission mode did not bypass it, because the gate runs inside the server.
2. **Desktop app:** elicitation is effectively unavailable. Writes there are refused because the
   gate fails closed. No write can happen without a human approval. The desktop app stays usable
   for read-only scenarios.
3. `host` mode is not needed and is not enabled (D-27).

## Limits of this evidence

- Raw diagnostics (`logs/`) are local and git-ignored by design (D-25). This table quotes their
  metadata fields.
- The client name is `claude-code` in both hosts. Row 2 is attributed to the desktop app by its
  version (2.1.330 vs. 2.1.332), its timestamp (matches screenshot 04) and the 43 ms response.
- An *approve* path in the CLI has not been run live yet. It is part of Scenario B, after Student A
  gives the go-ahead.
