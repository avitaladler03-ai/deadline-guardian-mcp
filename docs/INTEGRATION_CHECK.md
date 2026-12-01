# Phase 8 — integration check from a fresh clone

Run on 2026-12-01 (~22:00 Israel time) by the agent at Student A's request (Prompt 74), on Student A's
computer. Decision: D-45. No demo scenario was repeated; no draft, event or email was created.

## 1. Repository state before the check

| Check | Result |
|---|---|
| Local `main` vs `origin/main` | In sync (0 ahead, 0 behind), clean working tree |
| Latest commit | `82fe8ef` "Fix capacity double-count for existing plan blocks (D-44)", author `avitaladler03-ai` on GitHub |
| Visibility | Public (GitHub API, unauthenticated) |

## 2. Fresh clone, install and tests

A new clone of `https://github.com/avitaladler03-ai/deadline-guardian-mcp.git` into an empty temporary
folder **outside** OneDrive and outside the working copy.

| Step | Command | Result |
|---|---|---|
| Clone | `git clone https://github.com/avitaladler03-ai/deadline-guardian-mcp.git` | HEAD `82fe8ef`; 67 tracked files; no `token.json`, `client_secret*.json`, `credentials.json` or `.env` |
| Install | `uv sync` (uv 0.13.10) | Environment created from `uv.lock`; Python 3.13.2 (`requires-python >= 3.11`); MCP SDK 1.30.0 |
| Tests | `uv run pytest -q` | **88 passed** (credential-free; fakes only) |

## 3. Live read-only server check (`test_server.py`)

`test_server.py` was read first: it only starts `server.py` over stdio, lists the tools and calls
`list_events(days_ahead=1)`. It has no write path, so it was run without a further question.

| Step | Command (from the fresh clone) | Result |
|---|---|---|
| Credentials location | `GOOGLE_PRIVATE_DIR` pointed at the existing private folder outside the repository (D-07); nothing was copied into the clone | — |
| Live check | `uv run test_server.py` | Exit code 0. `tools/list` → exactly the 7 tools (`search_emails`, `read_email`, `create_draft`, `list_events`, `find_free_slots`, `create_event`, `validate_plan`); `list_events(days_ahead=1)` → OK, returning the expected events (MCP works, Seminar, Study group) |
| Side effects | `git status` in the clone; approval diagnostics | Clone unchanged; approval records unchanged (7) |

## 4. Are the installation instructions reproducible?

**The steps work, but they are not yet written down for a reader.** Everything in §2–§3 reproduced on
a clean clone with the commands above. However, the README does not yet contain installation
instructions, and the command that registers the server in Claude Code is not documented anywhere in
the repository. This is a Phase 9 task (README).

Verified sequence to document in the README:

```powershell
git clone https://github.com/avitaladler03-ai/deadline-guardian-mcp.git
cd deadline-guardian-mcp
uv sync
uv run pytest -q
# once, with your own Google OAuth client in a private folder outside the repo:
$env:GOOGLE_PRIVATE_DIR = "C:\google_secrets"
uv run setup_auth.py
uv run test_server.py
```

Registration in Claude Code, **derived from the current local registration** (`claude mcp get
gmail-calendar`: command `uv`, args `run --directory <project folder> server.py`, environment
`GOOGLE_PRIVATE_DIR`, `DG_APPROVAL_MODE=elicit`). It was **not re-executed** in this check, because
it would change the local Claude Code configuration:

```powershell
claude mcp add gmail-calendar -s local -e GOOGLE_PRIVATE_DIR=C:\google_secrets -e DG_APPROVAL_MODE=elicit -- uv run --directory <project folder> server.py
```

`setup_auth.py` was not re-run either (the token already exists; re-running it opens a Google sign-in).

## 5. Notes

- Claude Code CLI 2.1.333 was used for the demos; `/mcp` showed `gmail-calendar` connected with 7 tools.
- `link-mode = "copy"` in `pyproject.toml` (D-17) is needed only for OneDrive folders; it also worked in
  the clean clone outside OneDrive.
- The Google token was created in Testing mode on 2026-12-01; its refresh token expires after 7 days
  (around 2026-12-08). Any further live check must happen before then, or `setup_auth.py` must be re-run.
