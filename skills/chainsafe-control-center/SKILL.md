---
name: chainsafe-control-center
description: Keeps a project's durable knowledge and history in the repository, readable by any agent or person and sized to the project. Covers what it is, how it works, the decisions made and later superseded, how it runs, what was tried and what is still open. Use whenever the user wants to set up, organise, audit or update project docs or agent orientation (AGENTS.md, CLAUDE.md, README navigation, ARCHITECTURE.md, decision records or ADRs, OPERATIONS.md), wants a decision recorded or reversed, asks where knowledge should live, wants a handoff before ending or clearing a session, wants to resume earlier work, or coordinates several repositories that share architecture or contracts. Triggers on "control center", "set up docs for this repo", "record this decision", "we changed our mind on X", "write a handoff", "where did we leave off", "are these docs stale". Not for PR descriptions (chainsafe-pr-author), planning a code change (chainsafe-research-plan-implement) or reviewing code (chainsafe-code-review).
license: Apache-2.0
metadata:
  type: workflow
  origin: Peter Kalambet's Control Center pattern, first written for Codex
  curator: Peter Kalambet (ChainSafe CTO)
  authored-via: anthropic-skills:skill-creator (2026-12-14)
---

# Control Center

Durable, discoverable, trustworthy project knowledge, kept in the repository so that an engineer or an agent can understand the project, make informed decisions and resume work without reconstructing everything from a conversation.

**Success test:** a competent engineer or agent returning after six months can understand the project's purpose, find the relevant code, identify the important constraints and continue safely, without reading old conversation history. Use the least documentation that passes that test.

Document what is expensive to rediscover. Skip what the code, the git history or a linked source already says clearly.

## Why the repository, not the session

Claude's own context does not survive well enough to hold project knowledge:

- **Compaction summaries are lossy.** They keep what seemed relevant at the time and drop the rest, and nobody reviews them.
- **Personal memory is private.** Claude Code's auto-memory and `~/.claude` files belong to one person on one machine. Teammates and their agents never see them. ChainSafe's [memory conventions](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/memory-conventions.md) keep memory for personal, non-derivable facts.
- **Conversation is not reviewable.** A decision that lives only in chat cannot be found, checked or corrected. ChainSafe's [invariants](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/engineering-invariants.md#5-decisions-live-in-the-repo-not-in-chat) require decisions to live in the repo.

The Control Center is the shared, reviewed, version-controlled layer. It changes through PRs like the code it describes.

## The questions it answers

- What are we building, and why?
- How does the system actually work?
- Where does each responsibility belong?
- Why were significant decisions made?
- How is the system deployed, operated and verified?
- What has already been tried?
- What is still uncertain or unresolved?

A project does not need a file per question. A small project may answer all of them in a good README and a short `AGENTS.md`.

## Agent orientation in Claude Code: AGENTS.md and CLAUDE.md

`CLAUDE.md` is loaded into every Claude Code session in the repository, so each line costs context on every turn. Keep it to what every session needs:

- **`AGENTS.md` is canonical.** It holds the agent-facing orientation, which is the same for any tool: purpose in a sentence or two, hard constraints, how to build and test (or a link to where the README already says), the workflows that apply, related repositories, and pointers to the knowledge below. Codex and other agents read it directly.
- **`CLAUDE.md` imports it** with an `@AGENTS.md` line and adds only what is specific to Claude Code. If the repo has no Claude-specific guidance, the import line alone is enough.
- **Point, don't inline.** Link `ARCHITECTURE.md`, decisions and runbooks from `AGENTS.md` so they are read when a task needs them. `@`-imports are loaded every session, so import only what every session needs.
- **State the conventions, not only the folders.** "Decisions: `docs/decisions/`, one file per decision, superseded and never rewritten" lets Codex or any other agent keep the history the same way, without this skill. A bare folder name doesn't.
- **Directory-specific guidance** can go in a `CLAUDE.md` inside that directory. Claude Code loads it when work touches files there.

If a repository already has a working `CLAUDE.md` and no `AGENTS.md`, moving to `AGENTS.md` is a suggestion to the operator, not a precondition.

## The menu

A menu, not a required structure. Create a document only when there is a concrete need for it.

| Document | Holds | Create when |
|---|---|---|
| `README.md` | What the project is, how to start, a short "where things are" section | Always. Often enough on its own for a small project |
| `AGENTS.md` and `CLAUDE.md` | Agent orientation (see above) | Agents work in the repo |
| `docs/PRODUCT.md` | Users, problems, goals, non-goals, product principles | Product intent is not obvious from the README, or keeps being re-argued |
| `docs/ARCHITECTURE.md` | The system as it exists: components, responsibilities, dependencies, data flow, trust boundaries, failure modes | The structure cannot be learned quickly from the code layout |
| `docs/LIBRARIAN.md` | Navigation: where the authoritative docs, code, deployment definitions, external references and related repositories are | Navigation has outgrown a README section |
| `docs/OPERATIONS.md` | Build, deploy, configure, monitor, troubleshoot, recover | The project runs somewhere, and that knowledge is not already owned elsewhere |
| `docs/decisions/` | Significant decisions, with context, alternatives, trade-offs, assumptions and when to revisit | The first significant decision. One record is not speculative structure; it is the start of the history |
| `records/` | Historical evidence: completed plans, experiments, incidents, operational changes, handoffs | There is history worth keeping that is not current guidance |

Skeletons for the documents are in [`references/templates.md`](references/templates.md). Read it when you are about to create one.

Keep `records/` separate from current guidance. Records describe what was true and what happened then. Current guidance describes what is true now. Do not rewrite a record to match present knowledge. Write a new record or update the current guidance, and link the two.

`ARCHITECTURE.md` says which parts are implemented and which are proposed. A proposed component written in the present tense is a fabricated fact.

**ChainSafe defaults that already fill some slots:**
- Infrastructure mechanics live in `ChainSafe/infrastructure-general`. A product repo's `OPERATIONS.md` links there instead of copying it.
- Research and plans for a change follow [research-plan-implement](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/skills/chainsafe-research-plan-implement/SKILL.md). Its `plan.md` and decision log are already the handoff between its sessions.

## Decisions and the project's history

The Control Center should let someone see how the project got to where it is, not only where it is. Git history alone doesn't do that: commit messages are hard to find later, and they rarely say what was rejected or what would change the call.

**What counts as a significant decision:**
- it is hard or expensive to reverse;
- it constrains other people, teams or repositories;
- there were real alternatives;
- it is a "don't do X" rule, whose reason disappears the moment nobody remembers it.

A naming choice or a helper's shape is not one.

**How decision records work:**
- **One decision per file,** numbered: `docs/decisions/NNNN-<title>.md`. Start with the first significant decision, not after the third.
- **Write it in the PR that makes the decision,** so the reason ships with the code and is reviewed with it.
- **Reversal is a new record.** It says which record it supersedes and why the old reasoning no longer holds. On the old record, change only the status line, to "superseded by NNNN". Leave its reasoning as it was: it explains why the code looked the way it did back then.
- **Current guidance follows the latest record.** When a decision changes, update `AGENTS.md`, `ARCHITECTURE.md` and the README where they state the old rule, and link the new record. A stale "don't do X" in `AGENTS.md` misleads every agent that reads it.
- **Reversing a decision is the operator's call.** Record who agreed and when. If a change would contradict an accepted decision and nobody has agreed to revisit it, stop and raise it rather than writing the superseding record yourself.

**Plans become history when work ships.** In the final PR of a piece of work, move its `plan.md`, with its decision log, to `records/plans/<YYYY-MM-DD>-<topic>.md`. Any decision in that log that meets the bar above gets its own decision record as well. The plan keeps the detail and the decision record keeps the rule.

## Several repositories

When several repositories share product decisions, architecture, deployment or interface contracts, consider a dedicated Control Center repository (for example `project-foundation`). It owns:

- the product's vision and non-goals;
- how the sibling repositories relate;
- the system-level architecture and trust boundaries;
- the contracts between repositories;
- deployment topology and release coordination;
- decisions and plans that span repositories;
- shared operational history.

Each repository keeps its implementation-specific knowledge.

**Rules for multi-repository projects:**
- **Wait for a real need.** Don't create a Control Center repository just because several repositories exist. Create one when coordination keeps recurring and a shared source of truth would clearly help.
- **The repository itself needs approval.** Creating a GitHub repository creates an external resource, so it stops at the [gates](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#7-cost-and-external-resource-creation). Propose it with its reason and wait for the operator.
- **Confirm which repositories are related.** Use explicit project guidance or ask the operator. Two repositories sitting side by side on disk does not make them related.
- **Read siblings with `--add-dir`.** In Claude Code, `--add-dir` (or `/add-dir`) brings a sibling repository into the session. Read what the task needs from it. Edits stay within the scope the operator named ([invariant 1](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/agent-era-invariants.md#1-no-silent-edits-outside-the-operator-named-scope)). Respect access boundaries and how sensitive each repository is: don't copy content from a private repository into a public one.

## Where a piece of knowledge belongs

Ask: **"Which change would make this document wrong, and who would review that change?"** Put the knowledge next to that change and that reviewer.

- **API behaviour** goes with the API code, so the PR that changes it updates the doc.
- **Infrastructure procedure** goes in the infrastructure repo, so a pointer here does not go stale.
- **A product non-goal** goes in `PRODUCT.md`, reviewed by whoever owns the product.

Keep each fact in one place and link to it from everywhere else. A copy drifts as soon as the original changes. Of all the ways documentation goes stale, duplication is the cheapest to avoid.

## Evidence: intended, declared, observed

Three kinds of knowledge, and they can disagree:

- **Intended:** what specifications, plans and decisions say should happen.
- **Declared:** what code and configuration define.
- **Observed:** what has actually been run and verified, when, and how.

Infrastructure definitions drift from running systems. Tests pass without checking the behaviour that matters. Old docs go out of date. When sources disagree, investigate, and write down what is still uncertain.

**How to label claims:**
- Mark how you know each claim that matters: "declared in `deploy/values.yaml`", or "observed 2026-12-14 by running `make e2e`".
- Never present planned behaviour as implemented, or unverified behaviour as confirmed. This is the same no-fabrication rule ChainSafe applies to code ([invariant 2](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/agent-era-invariants.md#2-no-fabricated-apis-functions-files-or-references)).

Never put secrets, credentials or sensitive personal information in project documentation. Describe where a secret lives (for example "the 1Password item `relayer-prod`"), never its value.

## Modes

### Initialize

Use this when a project has no Control Center, or a weak one.

1. **Inspect before proposing.** Read the README, any existing docs, `AGENTS.md` or `CLAUDE.md`, the repository layout, CI and deployment definitions. Note what already works, what is missing, and what was hard for you to find. Your own difficulty in finding things is evidence of where navigation is missing.
2. **Propose the smallest structure that solves the actual problem.** List each file you would create or change, what it would hold, and why it earns its place. Say what you deliberately left out. Keep existing conventions that work.
3. **Write after the operator agrees.** A new top-level directory changes a team's conventions, so the operator decides. A README navigation section, a short `AGENTS.md`, and a decision record for each significant decision you find buried in chat, the README or `CLAUDE.md` can usually go straight into the proposal as drafts.

Running Initialize again on a project that has not meaningfully changed should produce no new documents and no edits. If it would, either the first pass was too thin or this one is inventing work.

### Maintain

Use this during implementation, as part of the change rather than as a separate phase.

1. **Check whether the change invalidates existing knowledge.** Watch for:
   - an architectural change;
   - a new or changed public interface;
   - a changed deployment procedure;
   - a new operational dependency;
   - changed product behaviour;
   - a changed security or permission boundary.
2. **Update the affected document in the same PR, if it is inside the task's scope.** If it is outside the scope (another team's repo, a record, a decision you were not asked to revisit), propose the update instead of making it silently.
3. **Record decisions as they are made.** A decision made during the work gets its record in the same PR. A change that reverses an accepted decision gets a superseding record, as [described above](#decisions-and-the-projects-history).
4. **Archive the plan when the work ships** (see above).
5. **Keep it proportional.** Most changes need no documentation update, and there is no mandatory documentation step for every task. Don't rewrite unrelated docs while you are there.

### Audit

Use this for a read-only assessment of what exists. Edit nothing during an audit.

**Look for:**
- stale or contradictory statements;
- significant decisions with no record;
- undocumented dependencies;
- broken links and navigation;
- knowledge kept in the wrong owner's repository;
- gaps between intended, declared and observed behaviour;
- duplicated or unnecessary documents;
- operational knowledge that exists only in conversation or someone's memory.

**How to check:**
- Check claims against the code and configuration. Don't check docs against other docs.
- For a wide sweep (every link, every file a doc mentions), delegate the search to subagents, and keep the judgment of what matters in the main session.

**Report each finding with:**
- what is wrong;
- why it matters (who gets misled, and into doing what);
- the evidence (file, line, command output);
- the smallest correction.

Order the findings by consequence. A clean audit is a valid result. Say so plainly rather than padding the report with optional suggestions. Keep "missing and needed" separate from "nice to have".

### Handoff

Use this when a session is ending, or before `/clear`, so that the next session (yours, a teammate's or another agent's) can continue.

**A handoff records:**
- the goal;
- the state you verified, and how you verified it;
- what is done and what is not;
- the decisions made, and why;
- the approaches that failed, and why;
- open questions;
- the single next meaningful action.

**Rules for a handoff:**
- Link the plan, the decisions and the PRs rather than restating them.
- Keep verified and assumed state apart. The next session acts on what you write, so an assumption written as a fact becomes their bug.
- **Where it goes:** if the work follows research-plan-implement, update `plan.md`. That is the handoff. Otherwise write `records/handoffs/<date>-<topic>.md` if the project keeps records, or give the handoff to the operator to place.

### Resume

Use this when picking up earlier work.

1. Read `AGENTS.md`, the latest relevant handoff or plan, and the decisions it links to.
2. **Check that its assumptions still hold before acting on them.** Check the branch state, whether the PRs merged, and whether the code still says what the handoff says. A handoff describes the moment it was written.
3. Tell the operator what changed since then before continuing.

## In the engineering workflow

- **Research:** read the relevant Control Center documents before rediscovering things, then verify the assumptions that matter against the code.
- **Planning:** name the repositories, contracts and decisions the change affects.
- **Implementation:** update the knowledge the approved change invalidates. Nothing more.
- **Review:** ask whether the change makes existing guidance wrong. Keep "missing essential knowledge" separate from "optional documentation". Only the first should block a PR.

## Independent judgment

This pattern is ChainSafe's default, not a checklist. Argue with it when a simpler or better approach exists. Explain why, compare the alternatives against the same success test, and recommend the best-supported one. The operator decides. Engineer and agent are [peers on judgment](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys).

**Things to avoid:**
- Don't create documents to satisfy the pattern.
- Don't keep a decision because it is written down. If the conditions that justified it have changed, say so.
- Don't add tooling, automation or structure without showing that it pays for itself.

The gates stay fixed:
- Pushing, merging and creating repositories wait for the operator.
- Secrets never enter documentation.
- Unverified state is never written up as verified.
