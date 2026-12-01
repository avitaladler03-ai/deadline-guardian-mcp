# Project Reflection – Deadline Guardian MCP

Group `noavital` · Avital Adler (Student A) · Noa Katz (Student B) · Assignment 03

This is our shared reflection, in the four sections of the L06 lesson. The draft was prepared with
ChatGPT's help from our documented project activities, then reviewed and approved by both of us; it is
inserted here unchanged (see [AI_USAGE.md](AI_USAGE.md)).

## 1. What did we ask the agent?

We asked the agent to develop Deadline Guardian, an MCP-based system that identifies academic deadlines in emails, checks available time in Google Calendar, and creates realistic work plans and Gmail drafts.

Throughout the project, we provided detailed instructions, defined functional requirements, established security boundaries, and divided the development process into smaller stages.

We learned that precise prompts are essential when working with AI agents. For example, when our instructions were not specific enough, the agent sometimes selected the wrong email. Defining the exact task, expected results, and permitted actions helped us maintain control over the development process.

## 2. How did we check that the result is correct?

We did not rely solely on the agent's reports. We used automated tests, live demonstrations, screenshots, approval logs, and independent checks of Gmail and Google Calendar.

We tested five advanced scenarios: ambiguous deadlines, infeasible work plans, duplicate prevention, prompt injection, and rejection of human approval.

During testing, we discovered a capacity calculation bug that counted existing work blocks twice. We investigated the problem, corrected the implementation, and added two regression tests.

The final implementation passed all 88 automated tests, all five advanced scenarios passed, and the project was successfully installed and tested from a clean GitHub clone.

This process demonstrated the importance of independently verifying AI-generated results rather than assuming that a successful response means the system works correctly.

## 3. Which tool did we leave out, and why?

We intentionally excluded tools for sending and deleting emails because these actions introduce unnecessary security and privacy risks.

Instead, our system creates Gmail drafts and leaves the final decision to send them under human control.

During the prompt injection demonstration, an email contained malicious instructions asking the agent to forward all emails and delete the original message. The system detected the suspicious instructions, warned the user, and stopped without performing any write operations.

This demonstrated that security should be enforced not only through prompts but also through architectural restrictions, limited tool availability, and human approval.

## 4. L05 vs L06: What changed?

In Lesson 5, we used a predefined Python program to interact directly with Google APIs. In Lesson 6, we developed an MCP server that exposes tools an AI agent can select and combine according to a natural-language request.

The MCP approach provides greater flexibility, modularity, and opportunities for automation. However, it also introduces additional responsibilities related to validation, security, permissions, and human supervision.

Through this project, we learned that developing an intelligent agent is not only about enabling automation. It is also about defining clear boundaries, verifying decisions, preventing unwanted actions, and ensuring that the user remains in control.
