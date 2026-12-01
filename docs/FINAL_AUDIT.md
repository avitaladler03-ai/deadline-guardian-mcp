# Phase 10 — final audit and submission checklist

Run on 2026-12-01 (~22:35 Israel time) at Student A's request (Prompt 79). Decision: D-49. No code
was changed, no demo was repeated, no Gmail or Calendar data was created.

## 1. Security audit (entire Git history)

Performed on a fresh clone of the public repository (HEAD `4473928`, 16 commits, branch `main` only).
Values were never printed; only locations and pattern types.

| Check | Result |
|---|---|
| Commit identities | 15 commits by Avital Adler and 1 by Noa Katz, all with GitHub **noreply** addresses (author and committer); co-author trailer `Claude Opus 5.5 <noreply@anthropic.com>` |
| Sensitive file names ever committed (`token*`, `*secret*`, `credentials*`, `.env`, keys, `.pdf`, `.docx`, slides, `.mcp.json`, local settings, `*-original*`, `logs/`) | None. 71 paths ever committed = 71 paths at HEAD (nothing was added and later removed) |
| Secrets in any version of any file or commit message (Google access/refresh tokens, API keys, OAuth client IDs/secrets, GitHub tokens, private keys, JSON secret fields) | None found (139 blob versions scanned) |
| Local Windows user paths / the user's name in paths | None |
| E-mail addresses | Only the lecturer's official contact from the assignment text (PRD OR-4 and one verbatim prompt), GitHub noreply addresses and test fixtures (`example.com`, `.invalid`, `a@b.com`-style). No student, partner or test-account address |
| 9-digit numbers (ID-like) | Only inside hashes (`REVIEWED.sha256`) and package URLs (`uv.lock`); no personal IDs |
| Screenshots | 31 PNGs; every hash matches `screenshots/REVIEWED.sha256`; no PNG metadata chunks (`tEXt`, `iTXt`, `zTXt`, `eXIf`); each screenshot has a single version in history (no unredacted earlier copy). 16–23 were checked visually during redaction, 08/09/12 spot-checked again in this audit |
| `.gitignore` | Blocks `token.json`, `client_secret*.json`, `credentials.json`, `.env`, `.mcp.json`, `logs/`, `*.pdf`, `*.docx`, `*-original*` |

**No security issue was found.**

## 2. Repository state and fresh clone

| Check | Result |
|---|---|
| Visibility | Public (GitHub API, unauthenticated); default branch `main`; not archived |
| Sync | Local `main` = `origin/main`, clean working tree |
| Fresh clone | `uv sync`, `uv run pytest -q` → **88 passed**; no secret files in the clone; clone unchanged afterwards |

## 3. Requirements checklist

Sources: the official requirements as relayed from Moodle and recorded in PRD §7.1 (the Moodle text
itself and the Word template were not available to the agent), the L06 slides, and the Assignment-01
grader feedback (GF). ✅ = met with evidence · ⚠️ = partly met · ⏳ = still to do.

| ID | Requirement | Status | Evidence / note |
|---|---|---|---|
| OR-1 | New repository for Assignment 03 only | ✅ | `deadline-guardian-mcp` (D-06) |
| OR-2 | Complete project on GitHub | ✅ | Fresh clone installs and passes 88 tests (§2) |
| OR-3 | Every member connects and contributes | ✅ | Student B: collaborator (D-34), commit `5e674af` (`safety.py`, 37 tests); see limitation L1 |
| OR-4 | Repository accessible to the lecturer or public | ✅ | Public (§2); must stay public until grading |
| OR-5 | Real Gmail draft | ✅ | Scenario B, E1 (`docs/DEMO_RESULTS.md`; screenshot 09) |
| OR-6 | Real Calendar event | ✅ | Scenarios B, C, E1 (screenshots 10, 13) |
| OR-7 | README with authentic Gmail and Calendar screenshots | ✅ | README §10 (09, 10, 13) |
| OR-8 | PRD in the repository | ✅ | `PRD.md` v1.0 |
| OR-9 | Each student submits the report individually in Moodle | ⏳ | Both students |
| OR-10 | 8-character group ID | ✅ | `noavital` (8 characters) |
| OR-11 | Official Word template, layout unchanged, exported to PDF | ⏳ | Download the latest template from Moodle (OQ-3) |
| OR-12 | File name `xxxxxxxx-ex02.pdf` | ⏳ | `noavital-ex02.pdf`; "02" vs "03" to confirm with the lecturer (OQ-1) |
| OR-13 | Realistic self-assessment grade | ⏳ | Suggested in the chat report; the students decide |
| OR-14 | Deadline 2026-12-08 at midnight | ⏳ | Team target 2026-12-07 |
| OR-15 | No medical documents or unnecessary private information | ✅ in the repository | §1; the PDF must be checked too |
| OS-1 | README with the prompts used | ✅ | README §9 + both prompt logs |
| OS-2 | Tool list, including the tools left out and why | ✅ | README §7 |
| OS-3 | No secrets in the repository | ✅ | §1 |
| OS-4 | Screenshots: `/mcp`, the request, the result | ✅ | 23 (`/mcp`), 07 (request dialog), 09/10 (results) |
| OS-5 | `reflection.md` (four L06 sections) | ✅ | Shared reflection; drafted with ChatGPT's help, approved by both students, disclosed (L4) |
| OS-6 | AI-usage declaration | ✅ | `AI_USAGE.md` (Claude Code and ChatGPT) |
| GF-1 | Numbered log of real prompts | ✅ | 80 (A) + 5 (B), verbatim, timestamps from transcripts |
| GF-2 | Frequent pushes with meaningful messages | ✅ | 16 commits over 2026-11-30 – 12-01, one per phase step |
| GF-3 | Both partners commit, push **and pull** | ⚠️ | Student B committed and pushed under her own verified account; her own `git pull` is not evidenced because she worked in Student A's clone (L1) |
| GF-4 | Own topic and visible human control | ✅ | 49 decisions with "Decided by"; every live write approved or declined by Student A in the server dialog |
| CR-1…CR-10 | Classroom baseline (server name, SDK, six tools, no send/delete, time zone, credentials outside the repo, < 150 lines, `.gitignore`, `test_server.py`, registration, Scenarios A–D) | ✅ | `tests/test_boundary.py`, `docs/INTEGRATION_CHECK.md`, `docs/DEMO_RESULTS.md` |

## 4. Limitations to state openly

- **L1 — Collaboration on one computer.** Student B worked on Student A's computer, in the same clone
  and with the shared Claude account, under her own Git identity and verified GitHub sign-in (D-35).
  One authentic commit by Student B; no separate pull from her own machine.
- **L2 — Screenshot 22a does not exist.** E3's `validate_plan` result is documented from the
  transcript; only `22b` exists. It was not recreated.
- **L3 — Live results predate the D-44 fix.** E1/E3 summaries show the old `free_capacity_minutes`;
  statuses and writes are unaffected.
- **L4 — Heavy, declared AI use.** Code and documents were produced with Claude Code; the reflection
  was drafted with ChatGPT's help and approved by the students (`AI_USAGE.md`).
- **L5 — Several demo attempts were stopped and repeated** (placeholder addresses, a too-broad search);
  all attempts are recorded, none hidden.
- **L6 — Writes require the CLI** (the desktop app declines elicitation automatically, D-26).
- **L7 — The Google token** (Testing mode) expires around 2026-12-08; further live checks must happen
  before then.
