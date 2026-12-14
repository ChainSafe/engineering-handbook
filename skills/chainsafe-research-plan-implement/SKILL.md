---
name: chainsafe-research-plan-implement
description: Research-first coding workflow that gates ALL non-trivial code changes behind a human-approved written plan. Use this skill whenever the user asks for any substantive code change — implementing a feature, refactoring, fixing a multi-file bug, adding an endpoint, integrating a service, migrating systems, or changing how an existing system works — EVEN IF they do not explicitly ask for "research" or a "plan." It enforces three artifacts (research.md, plan.md, annotated plan) that gate implementation behind operator approval. Triggers on "implement", "refactor", "fix this bug", "add a feature", "integrate", "migrate from X to Y", "rewrite", "wire up", "extend", "I want to add". Also covers breaking planned work into tracked units — "break this into issues", "decompose this", "create the epic", "what milestones do we need", "is this issue too big". Do NOT use for one-line typo fixes, pure formatting, lint-only changes, or other trivial single-file edits.
metadata:
  type: workflow
  origin: ~/.config/agents/research-plan-implement.md
  based-on: Boris Tane — https://boristane.com/blog/how-i-use-claude-code/
  curator: Peter Kalambet (ChainSafe CTO)
  authored-via: anthropic-skills:skill-creator (2026-05-27)
---

## Core principle

**Never write code until the human has reviewed and approved a written plan.**

Separate thinking from typing. Research prevents ignorant changes. The plan prevents wrong changes. The annotation cycle injects human judgement. Implementation runs without interruption once every decision has been made.

---

## Workflow pipeline

```
Research → Plan → Annotate (repeat 1–6×) → Decompose → Implement
```

**Research through decomposition run in one session.** The context built while reading the code is what makes the plan good, and the annotation rounds build on it.

**Implementation starts in a fresh session**, seeded from `research.md` and `plan.md` only (`/clear` in Claude Code, or a new session). The two files are the handoff, and that is a test of the plan: if a fresh session cannot implement from them, the plan is not finished. A clean context leaves the whole window for implementation and keeps abandoned research tangents and rejected approaches out of it. Staying in the same session is fine when the context is still small and the work is a single issue.

Research and planning are where model strength pays off: run them on an Opus-class model, at higher effort for hard or security-critical systems. Implementing an approved plan is mechanical and runs well at default effort. See [model and tool selection](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/model-and-tool-selection.md).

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

- A detailed explanation of the approach
- Code snippets showing actual changes
- File paths that will be modified
- Considerations and trade-offs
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

**After each annotation round:** Update the plan based on the notes, then **stop again** — do not implement yet. The cycle repeats 1–6 times until the human is satisfied.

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
- It carries no open design decision. Implementation of a bite-sized issue is mechanical.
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
| "Do not stop until all tasks and phases are completed" | Don't pause for confirmation mid-flow |
| "Do not add unnecessary comments or docs" | Keep the code clean |
| "Follow the strictness rules of the language skill" | Strict typing and error discipline per language — no `any` in TypeScript, no unjustified `unwrap` in Rust, and so on. The matching `chainsafe-*-developer` skill holds the rules |
| "Run its verification command" | Every task ends on a pass/fail signal; problems are caught where they were introduced |

Where the operator has set them up, hooks make verification deterministic rather than a matter of following instructions — for example a Claude Code `PostToolUse` hook that runs the formatter and typechecker after each edit, or a `Stop` hook that blocks finishing while tests fail. Hooks live in the operator's settings; the agent suggests them, it does not install them.

Implementation should be **boring**. All creative decisions were made in the annotation cycles.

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
- When something goes wrong, **revert and re-scope** rather than patching: *"I reverted everything. Now all I want is to make the list view more minimal — nothing else."*

---

## Key rules

1. **Never implement without an approved plan.** The plan document sits between the agent and the code.
2. **Research first, always.** Understand the existing system before proposing changes.
3. **Write artifacts, not chat.** All research, plans, and progress live in markdown files — not in conversation history.
4. **Respect the annotation cycle.** When told "don't implement yet," stop. Wait for human input.
5. **The artifacts carry the context.** Research, planning and decomposition share a session; implementation starts fresh from `research.md` and `plan.md`.
6. **The plan is the source of truth.** Mark tasks complete in the plan. Point back to it when context is needed.
7. **Keep implementation mechanical.** All decisions are pre-made. Execute the plan faithfully.
8. **Verify every task.** Each task in the plan has a pass/fail check; run it before marking the task done.
9. **Decompose before implementing.** Epic → milestones → bite-sized issues, approved as part of the plan. A PR can only be as small as the issue behind it.
10. **Never self-approve an oversized PR.** If the change won't fit one reviewable PR, stop and ask. The operator decides; the approval is recorded in the PR description.

---

*Based on [How I Use Claude Code](https://boristane.com/blog/how-i-use-claude-code/) by Boris Tane. Adopted into the ChainSafe Engineering Handbook by Peter Kalambet.*
