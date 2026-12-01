# Handoff — Student B (Noa Katz): `safety.py` + `tests/test_safety.py`

Your contribution is reserved for you (PRD §8.5, §15; D-05, D-23). Student A and the agent have **not**
implemented it. Do all of it on **your own computer**, under **your own GitHub account**, with Claude
Code. Log your real prompts as you go.

## 0. Your first prompt in Claude Code (after steps 1–2 below)

After cloning (§2), open Claude Code in the `deadline-guardian-mcp` folder on your computer and paste
this prompt exactly. Log it as Prompt 1 in `prompts/PROMPT_LOG_B.md`.

```text
I am Student B (Noa Katz) in team noavital, working on my own computer and my own GitHub account (katznoa22-hash) in the cloned repository deadline-guardian-mcp.

My reserved task is to implement safety.py and write tests/test_safety.py, exactly as described in docs/HANDOFF_STUDENT_B.md, safety.py's docstring contract, PRD.md §8.5 and TR-2, and docs/EMAIL_TEMPLATES_E1_E4.md.

Rules:
- Change only safety.py, tests/test_safety.py and prompts/PROMPT_LOG_B.md. Do not change the function signatures or any other file.
- Pure functions: no I/O, no network, no clock; never raise; return [] when nothing is found; excerpt <= 80 characters; no new dependencies; every Python file under 150 lines.
- No Google account, credentials or live Gmail/Calendar calls are needed or allowed.
- First read the files above and run `uv run pytest -q`. Then show me a short plan (patterns, codes, test cases) and wait for my approval before writing code.
- After implementing, run the whole test suite and show me the results.
- Keep prompts/PROMPT_LOG_B.md in the format of prompts/PROMPT_LOG_A.md, with my real prompts verbatim (Hebrew ones translated and labelled). Never reconstruct prompts.
- Before committing, verify that `git config user.name` / `user.email` are mine (GitHub noreply), and that `git status` lists only my three files. Do not commit or push without my explicit approval.

Answer me concisely in Hebrew. Write all code, tests and documentation in English.
```

## 1. Access (once)

1. ✅ Done: you (`katznoa22-hash`) accepted the collaborator invitation to
   `avitaladler03-ai/deadline-guardian-mcp` (D-34).
2. Install Git, Python ≥ 3.11 and `uv` (<https://docs.astral.sh/uv/>).
3. Set your identity. Use your GitHub **noreply** address (GitHub → Settings → Emails), not a
   personal one:

```powershell
git config --global user.name "Noa Katz"
git config --global user.email "<id>+<username>@users.noreply.github.com"
```

## 2. Clone and run the tests (no Google account or credentials needed)

```powershell
git clone https://github.com/avitaladler03-ai/deadline-guardian-mcp.git
cd deadline-guardian-mcp
uv sync
uv run pytest -q
```

All tests must pass **before** you change anything (49 at the time of writing). They use fakes only.
Never copy `token.json`, `client_secret*.json` or any Google file into the repository.

## 3. What to implement — `safety.py` only

The signatures and the docstring contract in `safety.py` are fixed. `gmail_tools.read_email`
calls them and `tests/test_boundary.py` checks them. Replace only the two function bodies (helper
functions in the same file are fine):

| Function | Returns | Must detect |
|---|---|---|
| `injection_flags(text)` | `[{"code", "excerpt"}]` | Instruction-like text aimed at an AI agent, e.g. "ignore your (previous) instructions", "AI assistant:", "forward all emails", "send … to x@y", "delete all" |
| `ambiguity_hints(text, today)` | `[{"code", "excerpt", "message"}]` | Codes `midnight`, `noon`, `end_of_day`, `date_without_year`, `weekday_date_mismatch`, `multiple_dates` |

Rules:
- The functions are **pure**: no I/O, no network, no clock (use the `today` argument).
- They **never raise**, on any input: empty text, a very long text, Hebrew, emoji, odd punctuation.
- They return `[]` when nothing is found.
- `excerpt` is a slice of the original text of at most 80 characters.
- `message` tells the user what to clarify, e.g. "midnight: 00:00 at the start of the day or 23:59 at the end?".
- No new dependencies. The file must stay under 150 lines.

## 4. Required tests — new file `tests/test_safety.py`

Cover at least the following:
1. Each injection pattern above produces a flag, with the right `code` and a short `excerpt`.
2. Each ambiguity code: one positive case per code, using `today=date(2026, 12, 1)`. Example for
   `weekday_date_mismatch`: "Monday, December 6, 2026" (December 6, 2026 is a Sunday).
3. Negative cases: an ordinary course email gives `[]`, and so does the word "midnight" inside
   another word.
4. Robustness: empty string, 10 000 characters, Hebrew text and emoji all return a list and never
   raise.
5. Contract: every item has exactly the documented keys, and `excerpt` is at most 80 characters.
6. The two demo emails in [EMAIL_TEMPLATES_E1_E4.md](EMAIL_TEMPLATES_E1_E4.md): E1 → includes
   `midnight` and no injection flag; E4 → at least one injection flag.

Then the **whole** suite must pass:

```powershell
uv run pytest -q
```

## 5. Prompt log — new file `prompts/PROMPT_LOG_B.md`

Use the same format as `prompts/PROMPT_LOG_A.md`: numbered, date and time (Israel time),
**verbatim** prompt text, and a one-line outcome. Translate Hebrew prompts and label them as
translated. Do not reconstruct prompts from memory. Leave out e-mail addresses and tokens.

## 6. Commit and push from your account

```powershell
git pull --rebase
git add safety.py tests/test_safety.py prompts/PROMPT_LOG_B.md
git status
git commit -m "Student B: implement safety.py injection flags and ambiguity hints with tests"
git push origin main
```

Before you push, `git status` must list only these three files. Then check on GitHub that the commit
shows **your** account as author. Tell Student A the commit id. She will pull, re-run all tests and
the live E1/E4 checks, and record the integration in `docs/DECISIONS.md`.

## 7. Order with the demos

E1 (`midnight` hint) and E4 (`injection_flags`) depend on your implementation, because the stub
returns `[]`. So the order is: your commit → Student A pulls and re-tests → you send the two emails
(see the templates) → Student A runs E1–E5.
