# Deadline Guardian — `gmail-calendar` MCP server

Assignment 03, Artificial Intelligence course · Group `noavital` · Avital Adler & Noa Katz

Deadline Guardian turns an assignment email into a validated, human-approved work plan in Google
Calendar plus a matching Gmail draft to the project partner — through a custom MCP server used by
Claude Code. Nothing is ever sent or deleted.

> **Status:** Phase 6 in progress — 47 automated tests pass. Elicitation tested: the Claude Code CLI shows the server's approval dialog; the desktop app declines automatically (writes refused, fail closed). Scenarios A–D done (B: 1 draft + 1 event; C: 1 event in a verified free slot; every write approved by Student A in the CLI; D: send and delete refused with zero tool calls; nothing sent or deleted). Next: Scenarios E1–E5 after approval.
> This README will become the full project report (architecture, setup, results, screenshots).

| Document | Purpose |
|---|---|
| [PRD.md](PRD.md) | Product requirements, architecture, traceability, review log |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Who decided what, and when |
| [prompts/PROMPT_LOG_A.md](prompts/PROMPT_LOG_A.md) | Numbered real prompts (Student A) |
| [docs/ELICITATION_TESTS.md](docs/ELICITATION_TESTS.md) | Approval-channel tests (desktop app vs. CLI) |
| [docs/DEMO_RUNBOOK_CLI.md](docs/DEMO_RUNBOOK_CLI.md) · [docs/DEMO_RESULTS.md](docs/DEMO_RESULTS.md) | Demo procedure and real results |
| [docs/HANDOFF_STUDENT_B.md](docs/HANDOFF_STUDENT_B.md) · [docs/EMAIL_TEMPLATES_E1_E4.md](docs/EMAIL_TEMPLATES_E1_E4.md) | Student B's task and the demo emails she sends |
