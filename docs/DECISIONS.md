# Decision log

Who decides: **Student A** = Avital Adler · **Student B** = Noa Katz · **Agent** = Claude Code (proposals
and technical execution only; every product decision below was approved by a student).
Prompt numbers refer to `prompts/PROMPT_LOG_A.md`.

| ID | Date | Decision | Decided by | Source / evidence |
|---|---|---|---|---|
| D-01 | 2026-11-30 | Restart the project under a phased specification (Phases 0–10, approval gates, PRD before code); earlier checkpoint plans cancelled | Student A | Prompt 3 |
| D-02 | 2026-11-30 | Concept **Deadline Guardian** chosen over five alternatives (scored comparison by the agent) | Student A | Prompt 4 |
| D-03 | 2026-11-30 | Add a 7th, read-only, deterministic tool `validate_plan`; keep the six classroom tools unchanged | Student A | Prompt 4; PRD §8.4 |
| D-04 | 2026-11-30 | Independent five-role review of PRD v0.2 by a separate Claude subagent (PM, MCP architect, security, QA, academic): 17 findings (1 critical, 7 high), all resolved in v0.3 | Agent proposed, Student A approved | PRD §21 |
| D-05 | 2026-11-30 | PRD v0.4: one authentic pull → contribution → commit → push cycle for Student B (owns `safety.py`); no separate Google Cloud project for B; immutable approved plans; fail closed if no verified approval channel; partial-failure recovery without automatic deletion | Student A | Prompt 5; PRD §21 |
| D-06 | 2026-11-30 | Private repository `deadline-guardian-mcp` on Student A's account; invite Student B and the lecturer; public only after a full history scan **and** Student A's approval | Student A | Prompts 4–5 |
| D-07 | 2026-11-30 | Google credentials only in `C:\google_secrets` (outside OneDrive and the repo); never shared between computers | Student A | Prompts 4–5 |
| D-08 | 2026-11-30 | Group ID `noavital`; report file name (`ex02` vs `03`) left open for the lecturer — official wording not changed | Student A | Prompt 4 |
| D-09 | 2026-11-30 | Earlier draft (cancelled plan) moved to a backup folder outside the project; integrity verified (4 628 files SHA-256, `git fsck`, identical 2-commit history). `.git` could not be moved by Windows, so it was copied, verified, then removed from the project | Student A approved; Agent executed | Phase 3 report |
| D-10 | 2026-11-30 | Course materials (slides, summary PDF) stay local and are excluded by `.gitignore` | Student A | Prompt 3 §8 |
| D-11 | 2026-11-30 | Prompt logs are generated from the real session transcript (verbatim English; Hebrew prompts translated and labelled) | Agent proposed, Student A approved scope | Prompt 5 §9 |
| D-12 | 2026-11-30 | Repository created by Student A in the GitHub web UI (no GitHub CLI); commits attributed to her GitHub-provided noreply address instead of a personal email | Student A | Prompts 6–7 |
| D-13 | 2026-11-30 | A dedicated Google account for demos/tests, separate from GitHub and personal mail; old L05 tokens not reused; account and scopes verified before any write | Student A | Prompt 7; PRD §10.3 |
| D-14 | 2026-11-30 | First push done **manually by Student A** after the agent's push was blocked by Claude Code's auto-mode permission classifier (the agent did not work around it). Verified: local = remote = `085b3ad`; author and committer = noreply; remote has exactly 5 files; no secrets, ID-like numbers or course materials | Student A executed; Agent verified | Prompts 8–10 |
| D-15 | 2026-11-30 | Repository made **public** (supersedes "private" in D-06) so the lecturer and grader have unrestricted access. Precondition: public-release audit of tracked files, prompt logs, commit metadata and full history — passed (only false positives: `.gitignore` patterns, the public noreply ID, Noa's public GitHub username). Residual, accepted: student names (needed for attribution) and the lecturer's official contact address quoted from the assignment instructions. **Verified after the switch:** anonymous web/raw access HTTP 200, API `visibility=public`, credential-free `git ls-remote`, course material 404 | Student A | Prompts 11–12 |
| D-16 | 2026-12-01 | Phase 4 done: new Google Cloud project `deadline-guardian-mcp` owned by the dedicated test account; Gmail + Calendar APIs; consent screen in **Testing** with that account as the only test user; exactly four scopes (`gmail.readonly`, `gmail.compose`, `calendar.events`, `calendar.freebusy`); Desktop OAuth client; token created by `setup_auth.py` (sign-in link pasted into the dedicated browser profile, explicit account choice). Verified: account confirmed by Student A; independent masked read-only check PASS (4/4 scopes, 4/4 API calls); secrets only in `C:\google_secrets`; old L05 credentials untouched. Note: `gmail.compose`/`calendar.events` allow more than we expose — draft-only and approved-event-only behaviour is enforced by the server (TR-7/TR-8) | Student A (manual steps, confirmation); Agent (script, verification) | Prompts 13–19 |
| D-17 | 2026-12-01 | `uv` link mode set to `copy` in `pyproject.toml` because OneDrive-synced folders reject uv's hardlinks (os error 396) | Agent (technical fix) | Prompt 13 |
| D-18 | 2026-12-01 | Implementation split into single-purpose modules to respect the 150-line rule: `server.py` (registration only), `actions.py` (tool behaviour), `approval.py`, `planning.py` (rules), `plan_model.py` (Plan, `plan_id`, canonical values), `calendar_tools.py`, `gmail_tools.py`, `google_auth.py`, `safety.py` | Agent (technical) | Prompt 20 |
| D-19 | 2026-12-01 | Approval: default `elicit` mode, fail closed (no elicitation or unknown mode => write refused); the approval text is rendered by the server from its frozen plan record, not from model text; one approval per plan; a no-op re-run (item already exists) asks nothing | Agent proposed per PRD §10.4; Student A approved PRD | Prompt 20 |
| D-20 | 2026-12-01 | Write order enforced by the server, not only by the prompt: a plan draft is rejected until every plan event exists (TR-13) | Agent (implements PRD TR-13) | Prompt 20 |
| D-21 | 2026-12-01 | Idempotency: event fingerprint `sha256(title, start, end)` in `extendedProperties.private.dg_fp`, looked up with `privateExtendedProperty`; drafts compared by To + Subject + body; `validate_plan` detects existing events with one `events.list` over the plan's time range (efficiency) | Agent (technical) | Prompt 20 |
| D-22 | 2026-12-01 | Classroom tool signatures kept as exact prefixes; only optional parameters appended (`plan_id`, `day_start`/`day_end`) - verified by an automated test | Agent (per PRD §8.1) | Prompt 20 |
| D-23 | 2026-12-01 | `safety.py` delivered as a stub with a fixed, documented interface and a contract test; the implementation and `tests/test_safety.py` are reserved for Student B | Student A (plan), Agent (stub) | Prompts 5, 20 |

## Pending decisions

| ID | Question | Owner | When |
|---|---|---|---|
| P-02 | Does Claude Code desktop support MCP elicitation? Decides `elicit` vs. verified `host` vs. fail closed | Agent tests at registration, Student A decides | Phase 6 |
| P-03 | Collaborator invitation for Noa (username `katznoa22-hash` unconfirmed) and her acceptance; lecturer needs none (public repo) | Student A sends; Noa accepts | Phase 3 → tracked until accepted |
