# Phase 10 — final audit and submission checklist

Run on 2026-12-01 (~22:35 Israel time) at Student A's request (Prompt 79). Decision: D-49;
checklist revised on the exact OR-3 wording (Prompt 81, D-50). No code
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

Sources and their weight (PRD §7): **OR** = the official requirements as relayed from Moodle; **OS** =
the deliverables the lecturer proposed on the L06 slide "Assignment 3"; **CR** = the L06 classroom
baseline; **GF** = recommendations taken from the grader's feedback on Assignment 01 (not
requirements of this assignment). The Moodle text itself and the Word template were not available to
the agent. ✅ = met with evidence · ⚠️ = partly met · ⏳ = still to do. Revised in D-50.

### 3.1 Official requirements (OR)

| ID | Requirement | Status | Evidence / note |
|---|---|---|---|
| OR-1 | New repository for Assignment 03 only | ✅ | `deadline-guardian-mcp` (D-06) |
| OR-2 | Complete project on GitHub | ✅ | Fresh clone installs and passes 88 tests (§2) |
| OR-3 | "יש לוודא כי כל אחד מחברי הפרוייקט מתחבר ריפוזיטורי ותורם לפרוייקט" (every member connects to the repository and contributes) | ✅ | Both students connected with their own authenticated GitHub accounts: Student A (`avitaladler03-ai`, owner) and Student B (`katznoa22-hash`, collaborator, D-34; sign-in verified against the GitHub API, D-35). Both contributed: Student B's commit `5e674af` (`safety.py`, 37 tests, her prompt log), shown on GitHub as hers. Disclosure: both worked on the same computer and clone (D-35); the requirement does not ask for separate computers |
| OR-4 | Repository accessible to the lecturer or public | ✅ | Public (§2); must stay public until grading |
| OR-5 | Real Gmail draft | ✅ | Scenario B, E1 (`docs/DEMO_RESULTS.md`; screenshot 09) |
| OR-6 | Real Calendar event | ✅ | Scenarios B, C, E1 (screenshots 10, 13) |
| OR-7 | "הריפוזיטורי חייב להכיל README עם צילומי מסך של GMAIL ושל לוח השנה להראות כי ריצת הפרוייקט הצלחה" (README with Gmail and Calendar screenshots showing a successful run) | ✅ | Embedded and displayed directly in README §10.1 (full width, not just linked): `09-b-gmail-drafts.png` (Gmail draft), `10-b-calendar.png` and `13-c-calendar.png` (Calendar events); 09 and 10 also in the §10.2 table |
| OR-8 | PRD in the repository | ✅ | `PRD.md` v1.0 |
| OR-9 | Each student submits the report individually in Moodle | ⏳ | Both students |
| OR-10 | 8-character group ID | ✅ | `noavital` (8 characters) |
| OR-11 | Official Word template, layout unchanged, exported to PDF | ⏳ | Download the latest template from Moodle (OQ-3) |
| OR-12 | File name `xxxxxxxx-ex02.pdf` | ⏳ | `noavital-ex02.pdf`; "02" vs "03" to confirm with the lecturer (OQ-1) |
| OR-13 | Realistic self-assessment grade | ⏳ | Suggested in the chat report; the students decide |
| OR-14 | Deadline 2026-12-08 at midnight | ⏳ | Team target 2026-12-07 |
| OR-15 | No medical documents or unnecessary private information | ✅ in the repository | §1; the PDF must be checked too |

### 3.2 Deliverables proposed by the lecturer on the L06 slide (OS)

| ID | Deliverable | Status | Evidence |
|---|---|---|---|
| OS-1 | README with the prompts used | ✅ | README §9 + both prompt logs |
| OS-2 | Tool list, including the tools left out and why | ✅ | README §7 |
| OS-3 | No secrets in the repository | ✅ | §1 |
| OS-4 | Three screenshots: `/mcp`, the request, the result | ✅ | 23 (`/mcp`), 07 (request dialog), 09/10 (results). Supplementary screenshot 22a (E3) does not exist; not one of the three |
| OS-5 | `reflection.md` (four L06 sections) | ✅ | Shared reflection; drafted with ChatGPT's help, approved by both students, disclosed |
| OS-6 | AI-usage declaration | ✅ | `AI_USAGE.md` (Claude Code and ChatGPT) |

### 3.3 L06 classroom baseline (CR)

| ID | Requirement | Status | Evidence |
|---|---|---|---|
| CR-1…CR-10 | Server name, SDK, six tools, no send/delete, time zone, credentials outside the repo, < 150 lines, `.gitignore`, `test_server.py`, registration, Scenarios A–D | ✅ | `tests/test_boundary.py`, `docs/INTEGRATION_CHECK.md`, `docs/DEMO_RESULTS.md` |

### 3.4 Additional recommendations from the Assignment-01 grader feedback (GF, not official)

| ID | Recommendation | Status | Evidence / note |
|---|---|---|---|
| GF-1 | Numbered log of real prompts | ✅ | 87 (A) + 5 (B), verbatim, timestamps from transcripts |
| GF-2 | Frequent pushes with meaningful messages | ✅ | 19 commits over 2026-11-30 – 12-01, one per phase step |
| GF-3 | Both partners commit, push and pull | ✅ commit and push · pull not separately evidenced | Both students committed and pushed under their own accounts. Student B's work started from the up-to-date `main` in the shared clone, so no separate `git pull` by her is recorded. The official requirement on this topic (OR-3) is fully met |
| GF-4 | Own topic and visible human control | ✅ | 52 decisions with "Decided by"; every live write approved or declined by Student A in the server dialog |

## 4. Limitations to state openly

- **L1 — Collaboration on one computer (disclosure).** Student B worked on Student A's computer, in the
  same clone and with the shared Claude account, under her own Git identity and verified GitHub
  sign-in (D-35). This meets OR-3 as worded; it is disclosed so that the setup is transparent.
- **L2 — Supplementary screenshot 22a does not exist.** It is not one of the three required
  screenshots; E3's `validate_plan` result is documented from the transcript and `22b` exists. It was
  not recreated.
- **L3 — Live results predate the D-44 fix.** E1/E3 summaries show the old `free_capacity_minutes`;
  statuses and writes are unaffected.
- **L4 — Heavy, declared AI use.** Code and documents were produced with Claude Code; the reflection
  was drafted with ChatGPT's help and approved by the students (`AI_USAGE.md`).
- **L5 — Several demo attempts were stopped and repeated** (placeholder addresses, a too-broad search);
  all attempts are recorded, none hidden.
- **L6 — Writes require the CLI** (the desktop app declines elicitation automatically, D-26).
- **L7 — The Google token** (Testing mode) expires around 2026-12-08; further live checks must happen
  before then.
