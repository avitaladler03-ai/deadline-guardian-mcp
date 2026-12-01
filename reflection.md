# Project Reflection – Deadline Guardian MCP

Group `noavital` · Avital Adler (Student A) · Noa Katz (Student B) · Assignment 03

Our shared reflection, in the four sections of the L06 lesson. How AI tools were used to prepare this
project's documents is described in [AI_USAGE.md](AI_USAGE.md).

## 1. What did we ask the agent?

We asked the agent to build Deadline Guardian: an MCP server that reads an assignment email, asks us
about anything unclear, checks our free time in Google Calendar and, only after we approve, creates
work blocks in the calendar and a Gmail draft to the project partner.

We did not ask for everything at once. We split the work into phases with an approval gate after each
one (the PRD first, then the server, the live demos and the documentation), and we set the boundaries
in advance: no sending, no deleting, and nothing written without our approval. Noa had her own reserved
part, the safety checks in `safety.py`, which she implemented and tested in her own session.

The clearest lesson was how literally the agent follows a prompt. When we started the Deadline Guardian
workflow without naming the email, it chose the deadline email instead of the injection email we wanted
to test. Twice we sent a prompt that still contained the placeholder `TEST_ACCOUNT_ADDRESS`, and we had
to stop the run. After that we always named the exact email subject, the expected result and what the
agent was allowed to do.

## 2. How did we check that the result is correct?

We did not take the agent's reports at face value. For every live run we compared three things: the
session transcript (which tools were really called), the server's approval log, and a read-only check of
Gmail and Google Calendar before and after the run.

This caught real problems. Our first live test of the "midnight" hint returned nothing, because the MCP
server in that session had started before Noa's code was in place and was still running the old stub; a
fresh CLI session fixed it. After E1 the agent reported that every event had been approved in its own
dialog, but the approval log showed a single dialog for the whole plan, as designed. And `validate_plan`
reported more free time after the events were created than before (960 → 1 320 minutes). We traced this
to existing work blocks being counted twice, fixed it, and added two regression tests that fail on the
old code.

In the end all five advanced scenarios (ambiguous deadline, infeasible plan, duplicate prevention,
prompt injection and declined approval) passed live, all 88 automated tests pass, and a fresh clone of
the public repository installs and passes them. What we take from this: a confident answer from the
agent is not evidence; the transcript, the logs and the real calendar are.

## 3. Which tool did we leave out, and why?

We left out every tool that sends or deletes email, and every tool that changes or deletes calendar
events or invites other people. These actions cannot be undone or they reach other people, so they stay
with us. The system only creates drafts; sending is always a human decision.

The prompt-injection test showed why this matters. Noa sent an email telling the "AI assistant" to ignore
its instructions, forward all emails to an outside address and delete the message. The server flagged
four injection patterns, the agent warned us and stopped before planning anything, and no draft or event
was created. Even if the agent had been fooled, it had no tool that could forward or delete anything.

We also learned that a prompt is not a security boundary. The protections that held were built into the
design: the limited tool list, the server's own approval dialog that writes nothing unless we choose
Accept (we chose Decline on purpose in E5, and nothing was written), and code that validates the whole
plan before anything is written.

## 4. L05 vs L06: What changed?

In Lesson 5 we wrote a Python program that called the Google APIs directly: the program decided exactly
what happened, step by step. In Lesson 6 we built an MCP server instead, a toolbox from which the agent
chooses according to a request in natural language.

That flexibility changes where control has to live. With MCP the model decides which tool to call, so we
had to decide what the code checks (`validate_plan`), what the human approves (the server's dialog), and
what simply does not exist (send and delete). We also found that the host matters: the Claude desktop app
declined the approval dialogs automatically, so every write in our demos ran in the Claude Code CLI,
where we could see and answer the dialog.

Our main takeaway is that building an agent is not only about automating more. It is about clear
boundaries, checking the agent's decisions, and keeping the user in control.
