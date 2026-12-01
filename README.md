# Deadline Guardian — `gmail-calendar` MCP server

Assignment 03, Artificial Intelligence course · Group `noavital` · Avital Adler & Noa Katz

Deadline Guardian turns an assignment email into a validated, human-approved work plan in Google
Calendar plus a matching Gmail draft to the project partner — through a custom MCP server used by
Claude Code. Nothing is ever sent or deleted.

> **Status:** Phase 5 complete — server implemented (7 tools, 1 prompt); 41 automated tests pass (unit, mocked integration, stdio protocol); live read-only checks pass. No live writes yet. Next: Phase 6 — registration in Claude Code and classroom demos.
> This README will become the full project report (architecture, setup, results, screenshots).

| Document | Purpose |
|---|---|
| [PRD.md](PRD.md) | Product requirements, architecture, traceability, review log |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Who decided what, and when |
| [prompts/PROMPT_LOG_A.md](prompts/PROMPT_LOG_A.md) | Numbered real prompts (Student A) |
