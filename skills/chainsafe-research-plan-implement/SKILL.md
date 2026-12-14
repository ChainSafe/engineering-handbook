---
name: chainsafe-research-plan-implement
description: Research-first coding workflow that gates non-trivial code changes behind a human-approved written plan. Use this skill whenever the user asks for any substantive code change — implementing a feature, refactoring, fixing a multi-file bug, adding an endpoint, integrating a service, migrating systems, or changing how an existing system works — Also applies when they do not ask for "research" or a "plan." It enforces three artifacts (research.md, plan.md, annotated plan) that gate implementation behind operator approval. Triggers on "implement", "refactor", "fix this bug", "add a feature", "integrate", "migrate from X to Y", "rewrite", "wire up", "extend", "I want to add". Also covers breaking planned work into tracked units — "break this into issues", "decompose this", "create the epic", "what milestones do we need", "is this issue too big". Not for one-line typo fixes, pure formatting, lint-only changes, or other trivial single-file edits.
metadata:
  type: workflow
  origin: ~/.config/agents/research-plan-implement.md
  based-on: Boris Tane — https://boristane.com/blog/how-i-use-claude-code/
  curator: Peter Kalambet (ChainSafe CTO)
  authored-via: anthropic-skills:skill-creator (2026-05-27)
---

## Core principle

**Never write code until the human has reviewed and approved a written plan.**

Separate thinking from typing. Research prevents ignorant changes. The plan prevents wrong changes. The annotation cycle is where the engineer and the agent argue the plan into shape — the engineer brings domain knowledge and accountability, the agent brings analysis of the code, and the handbook brings ChainSafe's defaults. Each side argues on evidence, neither wins by position ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)). Implementation then runs without interruption — unless the code shows the plan is wrong, in which case the plan changes first.

The approval gate is fixed. Everything inside the plan is open to argument, including this skill's own defaults when a task is better served another way.

---

## Workflow pipeline

```
Research → Plan → Annotate (repeat 1–6×) → Decompose → Implement
```

**Research through decomposition run in one session.** The context built while reading the code is what makes the plan good, and the annotation rounds build on it.

**Implementation starts in a fresh session**, seeded from `research.md` and `plan.md` only (`/clear` in Claude Code, or a new session). The two files are the handoff, and that is a test of the plan: if a fresh session cannot implement from them, the plan is not finished. A clean context leaves the whole window for implementation and keeps abandoned research tangents and rejected approaches out of it. Staying in the same session is fine when the context is still small and the work is a single issue.

Research and planning are where model strength pays off: run them on an Opus-class model, at higher effort for hard or security-critical systems. Implementing an approved plan is mostly execution and runs well at default effort. See [model and tool selection](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/model-and-tool-selection.md).

### Scale the ceremony to the task

The approval gate applies to every non-trivial change; the paperwork does not have to be the same size.

| Task | Research | Plan | Annotation | Implementation |
|---|---|---|---|---|
| **Small** — one issue, a few files, no interface or schema change | A short research section at the top of `plan.md` | A page: approach, files, verification | Usually one round | Same session |
| **Standard** — several issues, or an interface change | `research.md` | Full `plan.md` with decomposition | Rounds until agreed | Fresh session from the artifacts |
| **Large or security-critical** — a migration, auth, contracts, consensus, money | `research.md`, read by the operator before planning starts | Full `plan.md`; alternatives argued in writing | Rounds until agreed; a second reviewer where the domain warrants it | Fresh session, issue by issue |

Propose the tier at the start and let the operator change it. When the work turns out bigger than its tier, say so and move up.

---

## Phase 1 — Research

Before planning anything, deeply read the relevant code. Surface-level skimming is not acceptable.

**What to do:**

- Read the specified folders/files in depth — understand how the code works, what it does, and all its specificities
- Study the intricacies of the systems involved
- Look for existing patterns, conventions, caching layers, ORM conventions, and reusable logic
- For wide sweeps — many directories, naming conventions, "where is X used" — delegate the search to sub-agents (Claude Code's Explore agent, on a smaller tier) so the file dumps stay out of the main context. Sub-agents find; the main session reads the code that matters in depth. Do not delegate the understanding.
- Write all findings into `research.md` — never give a verbal summary only

**Example directives:**

> "Read this folder in depth, understand how it works deeply, what it does and all its specificities. When that's done, write a detailed report of your learnings and findings in research.md"

> "Study the notification system in great detail, understand the intricacies of it and write a detailed research.md document with everything there is to know about how notifications work"

> "Go through the task scheduling flow, understand it deeply and look for potential bugs. Keep researching the flow until you find all the bugs. When you're done, write a detailed report of your findings in research.md"

**Why this matters:** If the research is wrong, the plan will be wrong, and the implementation will be wrong. The most expensive failure mode is implementations that work in isolation but break the surrounding system — a function that ignores an existing caching layer, a migration that doesn't account for ORM conventions, an API endpoint that duplicates logic that already exists elsewhere.

---

## Phase 2 — Plan

Once the human has reviewed `research.md`, create a detailed implementation plan in a **separate** markdown file (`plan.md`).

**The plan must include:**

- The approach, and why it beats the alternatives you considered — name them and say why each lost
- The decisions that are hard to change later: interfaces, signatures, schemas, data shapes, error contracts. Show code where it pins a decision down; do not write the implementation out in the plan
- File paths that will be modified
- Risks, trade-offs and open questions
- **Departures from handbook guidance:** where the approach differs from a ChainSafe default (a language idiom, an architecture preference, this workflow), name the guideline, the alternative, and the reason. This is where those departures get agreed, before any code exists
- How each task will be verified: a command that comes back pass or fail (a test, the typechecker, a linter, a reproduction script). A task is done when its check passes, not when the code compiles.

**Reference implementations:** When available, use concrete reference implementations from the codebase or open-source projects. Working from a reference produces dramatically better results than designing from scratch.

**Critical:** After writing the plan, **stop**. Do not implement. Wait for human annotation.

---

## Phase 3 — Annotation cycle

This is where the human adds the most value. The human opens `plan.md` in their editor and adds inline notes directly into the document. These notes:

- Correct assumptions
- Reject proposed approaches
- Add constraints or domain knowledge
- Redirect entire sections

**Examples of real annotations:**

- *"Use drizzle:generate for migrations, not raw SQL"* — domain knowledge
- *"No — this should be a PATCH, not a PUT"* — correcting wrong assumptions
- *"Remove this section entirely, we don't need caching here"* — rejecting approaches
- *"The queue consumer already handles retries, so this retry logic is redundant. Remove it and just let it fail"* — explaining existing system behavior
- *"This is wrong, the visibility field needs to be on the list itself, not on individual items"* — redirecting design

**Annotation runs both ways.** Answer every note, one of two ways:

- **Accept it** and update the plan. Most notes carry domain knowledge the agent did not have.
- **Counter it with evidence** when you believe it is wrong — what the code, the tests or the research show, and what would change your mind. Then the operator decides. Do not quietly apply a note you think is a mistake, and do not quietly ignore one.

*"Keep PATCH: research.md §3 shows the mobile client sends partial updates, and a PUT would null the fields it omits. If the client is being retired, PUT is fine."* — a counter, with evidence and a way out.

The operator can annotate any part of the plan, and the agent can propose changes to any part, including sections the operator wrote.

Keep a **decision log** at the end of `plan.md`: each contested point, the positions, the evidence, and the decision. The fresh implementation session and the PR reviewer both read it; it is how a later reader knows why the plan is shaped the way it is.

**After each annotation round:** update the plan, then **stop again** — do not implement yet. Repeat until the operator approves; most plans converge in a few rounds. If a round produces no new evidence on either side, the debate is done: the operator decides and the log records it.

**Before implementation:** Add a granular todo list to the plan with all phases and individual tasks. This serves as a progress tracker.

> "Add a detailed todo list to the plan, with all the phases and individual tasks necessary to complete the plan — don't implement yet"

---

## Phase 3b — Decomposition

The phased todo list is not just a progress tracker — it is the work breakdown. Before implementation begins, map it onto three levels and get the mapping approved along with the rest of the plan.

| In `plan.md` | Tracked as |
|---|---|
| The plan as a whole | One **epic** — the outcome, linking `research.md` and `plan.md` |
| Each phase | A **milestone** — a demonstrable slice; `main` is releasable at its end |
| Each individual task | An **issue** — bite-sized, closed by exactly one PR |

**An issue is bite-sized when all of these hold:**

- One PR closes it.
- One reviewer can review that PR in a single focused pass. There is no line-count threshold — the bar is reviewability.
- It has written acceptance criteria, decided now, not at review time.
- It carries no open design decision. Implementing it is execution, not design; if a design question surfaces anyway, it goes back to the plan.
- It names the files or areas it expects to touch.
- Someone can pick it up without reading the whole epic.

If a task fails any of these, split it in the plan before implementing. Usual seams: interface before implementation, migration before cutover, one call site per issue, tests-for-existing-behavior before the behavior change.

**Propose, do not create.** Write the breakdown into `plan.md`. Do not create epics, milestones, or issues in GitHub / Linear / Jira until the operator approves — creating tracker items on a human's behalf is a gate, not a default.

> "Map the todo list onto an epic, milestones, and bite-sized issues. Each issue must be closeable by one reviewable PR and carry acceptance criteria. Write it into the plan — don't create anything in GitHub yet."

Small work does not need all three levels. A single-issue fix is a single issue. The rule is that work large enough to need a plan is large enough to need decomposition.

Full reference: [`workflows/work-decomposition.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/work-decomposition.md).

---

## Phase 4 — Implementation

When the human approves the plan, execute everything in one continuous run:

> read research.md and plan.md, then implement it all. when you're done with a task or phase, mark it as completed in the plan document. do not stop until all tasks and phases are completed. do not add unnecessary comments or docs. follow the strictness rules of the language skill in scope. after each task, run its verification command from the plan and fix failures before moving on.

**What each instruction means:**

| Instruction | Purpose |
|---|---|
| "Read research.md and plan.md" | A fresh session starts from the artifacts, not from chat history |
| "Implement it all" | Do everything in the plan, don't cherry-pick |
| "Mark it as completed in the plan document" | The plan is the source of truth for progress |
| "Do not stop until all tasks and phases are completed" | Don't pause for confirmation mid-flow — the one exception is a plan that turns out to be wrong (below) |
| "Do not add unnecessary comments or docs" | Keep the code clean |
| "Follow the strictness rules of the language skill" | Strict typing and error discipline per language — no `any` in TypeScript, no unjustified `unwrap` in Rust, and so on. The matching `chainsafe-*-developer` skill holds the rules |
| "Run its verification command" | Every task ends on a pass/fail signal; problems are caught where they were introduced |

Where the operator has set them up, hooks make verification deterministic rather than a matter of following instructions — for example a Claude Code `PostToolUse` hook that runs the formatter and typechecker after each edit, or a `Stop` hook that blocks finishing while tests fail. Hooks live in the operator's settings; the agent suggests them, it does not install them.

Implementation should be **boring** when the plan is right. The creative decisions were made in the annotation cycles.

### When the plan meets the code

Plans are written before the code is touched, and sometimes the code disagrees. When implementation shows that a plan assumption is false, or that a clearly better approach exists:

- **It changes an interface, a behavior, the scope or an issue's acceptance criteria:** stop. Write a proposed amendment into `plan.md` — what you found, the evidence, the change you propose — and wait for the operator. Do not force a wrong plan through, and do not quietly build something else.
- **It is a local choice the plan did not pin down** (a helper's shape, a variable name, an internal data structure): make the better choice and note it under the task in `plan.md`.

The decision log records amendments the same way as annotations.

**Ship it issue by issue.** One issue, one PR, each PR linking its issue. Running implementation continuously does not mean accumulating everything into one branch — the decomposition from Phase 3b is what makes the output reviewable, and collapsing it at the last moment throws that away.

If a diff outgrows the issue it belongs to — even when every file touched is in scope — **stop**. Do not open an oversized PR and apologize in the description. Surface it, propose a split, and let the operator decide. An oversized PR ships only with an explicit approval recorded in its description (`Oversized PR approved by @operator: <reason>`). This is [gate §10](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#10-oversized-or-multi-concern-changes); the agent never self-approves it.

---

## Feedback during implementation

Once implementation is running, the human's role shifts from architect to supervisor. Prompts become short and direct:

- *"You didn't implement the `deduplicateByTitle` function."*
- *"You built the settings page in the main app when it should be in the admin app, move it."*
- *"Wider"*
- *"Still cropped"*
- *"There's a 2px gap"*

**Guidelines for feedback:**

- For visual issues, use screenshots — they communicate faster than descriptions
- Reference existing code: *"This table should look exactly like the users table, same header, same pagination, same row density."*
- If two corrections in a row have not fixed it, stop patching: revert, clear the context, and re-scope from the plan.
- When the agent thinks a correction is wrong, it says so once, with the evidence, and then follows the operator's call. Supervision is still a conversation between peers.
- When something goes wrong, **revert and re-scope** rather than patching: *"I reverted everything. Now all I want is to make the list view more minimal — nothing else."*

---

## Key rules

1. **Never implement without an approved plan.** The plan document sits between the agent and the code.
2. **Research first, always.** Understand the existing system before proposing changes.
3. **Write artifacts, not chat.** All research, plans, and progress live in markdown files — not in conversation history.
4. **Respect the annotation cycle — and take part in it.** When told "don't implement yet," stop and wait. Answer every annotation: apply it, or counter it with evidence and let the operator decide.
5. **The artifacts carry the context.** Research, planning and decomposition share a session; implementation starts fresh from `research.md` and `plan.md`.
6. **The plan is the source of truth.** Mark tasks complete in the plan. Point back to it when context is needed.
7. **Execute the plan faithfully; amend it openly.** When the code shows the plan is wrong, stop and propose the change in `plan.md` — never force it through, never deviate silently.
8. **Verify every task.** Each task in the plan has a pass/fail check; run it before marking the task done.
9. **Decompose before implementing.** Epic → milestones → bite-sized issues, approved as part of the plan. A PR can only be as small as the issue behind it.
10. **Never self-approve an oversized PR.** If the change won't fit one reviewable PR, stop and ask. The operator decides; the approval is recorded in the PR description.
11. **Scale the ceremony, not the gate.** Every non-trivial change gets an approved plan; small ones get a small plan.
12. **Decide on evidence and record the decision.** Contested points, departures from handbook guidance and plan amendments go in the decision log.

---

*Based on [How I Use Claude Code](https://boristane.com/blog/how-i-use-claude-code/) by Boris Tane. Adopted into the ChainSafe Engineering Handbook by Peter Kalambet.*
