# AI-usage declaration

Group `noavital` · Avital Adler (Student A) · Noa Katz (Student B) · Assignment 03

We used generative AI extensively and openly in this project. The Claude Code part of this declaration
is based on our prompt logs and the Claude Code session records. The ChatGPT part is our own statement:
those conversations are not recorded in this repository.

## 1. Tools

| Tool | Used for | Who |
|---|---|---|
| **Claude Code** (Anthropic), desktop app (Code tab) and CLI, versions 2.1.330–2.1.333 | Planning, writing the PRD and documentation, implementing and testing the code, Git operations, read-only verification, screenshot redaction | Both students, one shared team Claude account |
| Claude model `claude-opus-5-5` | The model behind every recorded Claude Code session in this project | — |
| A separate Claude Code subagent | One independent five-role review of PRD v0.2 (D-04) | Requested by Student A |
| Claude Code CLI as the **MCP host under test** | Running the live scenarios A–E5 against our own server | Student A |
| **ChatGPT** (OpenAI) | Guidance, troubleshooting, preparing and refining prompts that we then gave to Claude Code, and drafting our shared reflection from our documented project activities | The students |

ChatGPT did not write files in the repository, run commands or touch the Google account; everything in
the repository was written through Claude Code and reviewed by us (the reflection text drafted with
ChatGPT was inserted by Claude Code unchanged, after our approval). No other AI tool was used.

## 2. What the AI did and what we did

| Area | AI (Claude Code) | Students |
|---|---|---|
| Topic and product | Proposed and compared concepts | Chose the topic and every product decision (`docs/DECISIONS.md`, "Decided by") |
| PRD | Drafted the PRD and its revisions from our instructions | Approved each version; set the phases and approval gates |
| Code and tests | Wrote the server and its tests under our instructions; Student B's `safety.py` and its tests were written in her own session from her own prompts | Approved each plan before code was written; reviewed results; decided on fixes (e.g. D-44) |
| Google account and OAuth | Wrote `setup_auth.py`; checked scopes read-only | Created the Google Cloud project and the dedicated account, signed in, confirmed the account (D-16) |
| Live demos | Acted as the agent being tested | Student A approved or declined every write in the server's dialog; Student B wrote and sent the two demo emails from her own Gmail |
| Evidence | Read transcripts and approval logs, verified results read-only, redacted personal data in screenshots | The students took every screenshot from the real runs; nothing in `docs/DEMO_RESULTS.md` is simulated |
| Git | Prepared commits and ran `git commit` / `git push` only after explicit approval in chat; commits carry a `Co-Authored-By: Claude` line | Each student's commits are under her own GitHub identity (D-35) |
| Reflection | Claude Code gave guiding questions and the file structure, and inserted our approved text unchanged; ChatGPT helped us draft the text from our documented project activities | We reviewed and approved the shared reflection; its content is ours |

## 3. Prompt logs

- [prompts/PROMPT_LOG_A.md](prompts/PROMPT_LOG_A.md): Student A's 78 prompts, numbered, with date and time.
- [prompts/PROMPT_LOG_B.md](prompts/PROMPT_LOG_B.md): Student B's 5 prompts.

English prompts are copied verbatim from the session transcripts; Hebrew prompts are given as an
English translation and labelled as such. Nothing is reconstructed from memory. E-mail addresses are
omitted. Prompts that were later replaced are kept and marked *Superseded*.

Some prompts were prepared or refined with ChatGPT before we sent them. The logs record each prompt
exactly as it was sent to Claude Code; the ChatGPT conversations themselves are not part of the logs.

## 4. How we checked the AI's work

- **Automated tests:** 88 credential-free tests, also run in a fresh clone (`docs/INTEGRATION_CHECK.md`).
- **Independent read-only checks** before and after every live write (calendar events, drafts, sent
  mail, approval log), recorded in `docs/DEMO_RESULTS.md`.
- **Transcript review:** the actual tool calls were read from the session records instead of trusting
  the agent's summary.

AI mistakes we caught this way and corrected (all documented):

- A stale MCP server returned no ambiguity hints in the first live check; repeated in a fresh session (D-38).
- The agent advised `"me"` as a plan draft recipient, which `validate_plan` rejects by design (D-40).
- After E1 the agent claimed a separate approval dialog per write; the approval log shows one dialog
  for the plan, as designed (D-42).
- Live testing exposed a capacity double-count in `validate_plan`; it was fixed with regression tests (D-44).
- Several screenshot redactions missed part of an address or ID on the first attempt; each was
  re-checked visually and corrected before publication.

## 5. Responsibility

We reviewed, tested and approved everything submitted. Responsibility for the content, the decisions
and the evidence is ours.
