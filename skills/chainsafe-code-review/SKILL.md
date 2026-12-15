---
name: chainsafe-code-review
description: Universal code-review framework at ChainSafe — language-agnostic principles plus the two reviewer modes (operator-reviewing-agent and agent-reviewing-PR). Use this skill whenever the user is reviewing a PR, asking for a code review, checking how to review, deciding what to flag vs fix, or handling a review disagreement. Also applies when the user does not ask for "review", for example "look at this PR", "check this diff", "what should I look for in this PR", "is this code OK", "how do I review", "approve this PR", "block this PR", "review disagreement", "review comments", "nit prefix", "should I flag this". For language-specific review (Go, Rust, TypeScript, Solidity), additionally load the corresponding language reviewer skill (chainsafe-go-reviewer, chainsafe-rust-reviewer, and so on). For PR authoring (outgoing), use chainsafe-pr-author.
metadata:
  type: workflow
  source: workflows/code-review.md
  authored-via: anthropic-skills:skill-creator (2026-05-27)
---

# Code Review

Universal review framework at ChainSafe. Two reviewer modes; language-specific surface lives in the language reviewer skills. Full reference: [`workflows/code-review.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/code-review.md).

## How to use this skill

These are ChainSafe's review defaults. Reviewer and author — human or agent — are peers: a comment carries weight because of its evidence, not because a rule or a role says so. When you and the author disagree, state both positions and what would settle them; if it does not converge, the operator decides and the reasoning is recorded on the PR ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)). The fixed lines are the [gates](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md) and HARD FAIL checks, which a human clears.

## Universal principles

- **Approve when the change improves overall code health.** "Perfect" isn't the bar. Forward progress against current quality is.
- **Technical facts and data overrule opinions and personal preferences.** If two designs are equally valid, respect the author's choice.
- **Evidence first, then convention.** Where the question is taste rather than evidence: established codebase conventions beat personal preference, and the style guide is the default when the codebase is silent. None of these outranks a demonstrated failure — or a demonstrated better approach.
- **Prefix nits.** Taste/preference/teaching comments get `nit:` prefix so author knows they can ignore.
- **Note the good things.** Reviews skewed toward only-mistakes train authors to be defensive.

## What to look for

- **Design.** Do the pieces fit? Readability beats DRY.
- **Functionality.** Does the code do what was intended? Is the intent good for users + future developers?
- **Complexity.** Especially over-engineering. Solve the problem you have now.
- **Naming.** Long enough to communicate, short enough to read.
- **Comments.** Explain *why*, not *what*.
- **Every line.** Look at every assigned line.
- **Context.** Sometimes pull the branch.
- **Size.** Can you review this in one focused pass? A PR should close one bite-sized issue.

## Reviewing an oversized PR

Check size first — it determines whether the rest of the review is real.

- **Send it back before reviewing it.** "This closes three issues; please split" is a complete first review.
- **Unless it carries a recorded approval** (`Oversized PR approved by @operator: <reason>`). Then review on the merits — and say so if the reason doesn't hold up.
- **Check the exemptions are clean.** Renames, deletions, generated code, lockfile bumps may be large only if that's *all* they are. A logic change hiding in a 4,000-line regeneration is what this catches.
- **Never approve a large PR you skimmed.** Say you don't have time instead. Blind approval is worse than a slow review.

[Gate §10](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#10-oversized-or-multi-concern-changes); author's side in [`workflows/pr-authoring.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/pr-authoring.md#when-a-pr-has-to-be-bigger).

## Speed of review

Default service level: **review within one business day**. If you can't, say so and propose when you can. If author is blocked on critical path, drop other work for it.

This applies to agent reviewers too — agents that "review eventually" defeat the purpose.

## Mode (a) — Operator reviewing agent output

Most ChainSafe PRs in the v2 era have an agent in the author chair. What to verify:

- **The plan matches the diff.** Drift between linked `plan.md` and the diff is the most common quiet failure.
- **Fabrication.** Imports that don't exist, wrong-signature function calls, broken handbook page references. Verify.
- **Silent scope creep.** Files in the diff not in the original plan — PR description should name each with a reason.
- **Collapsed decomposition.** The plan named several issues; the agent shipped one PR. Every file authorized, but the slicing wasn't — the most common way an agent produces an unreviewable diff while staying in scope. Send it back to the plan.
- **Over-eager refactor.** Each unrelated improvement is its own PR.
- **Generic comments.** Cut comments that restate what the code does.
- **Test theatre.** Tests asserting "function was called" rather than its effect. Read test bodies.
- **Type laxity.** `any`, `unknown`, untyped returns, missing error handling.
- **Undeclared operational contract.** Env vars, config, secrets, schema/migrations, ports, or a public signature changed without an Operational impact declaration — the change that becomes Infra's problem later (Engineering Invariant 8).
- **Unflagged departures.** A departure from a handbook guideline is fine when it is named and argued (in `plan.md` or the PR); a silent one is a finding.

When you challenge the agent's work, expect a peer's answer: it defends what it can support with evidence and concedes what it can't. An agent that reverses itself on tone alone, or digs in without evidence, is failing the contract either way.

### When to demand re-plan vs accept vs reject

- **Re-plan:** diff drifted from plan; agent made unapproved design choices; unrelated changes included; fabrication present; several planned issues collapsed into one PR. Go back to the plan; don't patch.
- **Accept with notes:** minor issues that don't change the shape.
- **Reject entirely:** wrong direction. Close PR; reopen with fresh plan.

### What the operator cannot delegate

- The merge decision.
- The judgment on whether HARD FAIL findings are properly addressed.
- The sign-off that the audit trail is sufficient.

## Mode (b) — Agent reviewing a PR

### Checklist

- Check size and scope first: one issue, one reviewable pass? Flag before spending effort on the contents.
- Confirm an oversized PR carries a recorded operator approval; flag its absence as a gate §10 finding.
- Run lint/type-check/test against the branch; report failures.
- Diff against the linked plan or spec; flag deviations.
- Apply the language reviewer skill for each language in the diff (`chainsafe-go-reviewer`, `chainsafe-daml-reviewer`, and so on).
- Check PR-description completeness (what/why/acceptance/**operational impact**/AI declaration/scope flags); flag undeclared env-var / config / schema / public-signature changes.
- Verify references are real.
- Flag missing or thin commit messages.

### Reason about the change, don't match patterns

Checklists say where to look; they don't say what is wrong. A finding is worth raising when you can show what goes wrong.

1. **Start from intent.** What is this change for — the PR description, the linked issue or plan? Does it actually solve that problem, and is there a simpler change that would? Questioning the premise is part of the review.
2. **Run, don't eyeball.** Build, test, lint and type-check the branch with the project's own commands (its CI workflow or Makefile), plus what the language reviewer skill lists. A failure you ran beats a failure you imagined. If you could not run something, say so — the review is then read-only.
3. **Look for how it breaks.** For each changed path: which inputs, states, orderings or concurrent interleavings make it misbehave? For security-critical code, how would an adversary use it?
4. **Give evidence for every finding:** where (`file:line`), the concrete failure (this input or state → this wrong result), the severity, and your confidence — *verified* (you ran it), *traced* (you followed the code), or *suspected* (phrase it as a question).
5. **Try to disprove each finding before reporting it.** Read the callers, the tests, the code that might already handle the case. Drop what does not survive. A few true findings beat many plausible ones.
6. **Treat guidelines as context, not as the argument.** "The handbook prefers X" explains why you looked; the failure scenario is the argument. A departure the author justified, with no failure scenario, is a note or a `nit:` at most — and if the guideline is what's wrong for this code, say so.
7. **Review with fresh eyes.** If this session wrote or planned the code, review it from a fresh context — a sub-agent given only the diff, the PR description and the relevant skills, not your reasoning — because a reviewer who shares the author's assumptions misses the same things. In Claude Code, the built-in `/code-review` (and `/security-review` for security-critical code) can do the bug hunt; apply ChainSafe's severity tiers, HARD FAIL rules and override mechanics to what it finds.
8. **Hold findings on evidence, in both directions.** If the author or operator pushes back without new evidence, keep the finding and restate the failure scenario. If they show you are wrong, withdraw it and say what changed your mind. "Just LGTM it" is not evidence.

### Flag vs fix in place

- **Flag, don't fix:** design choices, complexity, naming, anything subjective.
- **Suggest with code suggestion:** trivial nits (typos, lint, formatting).
- **Never fix and push to author's branch** without explicit operator authorization.

### How to phrase comments

- Lead with concern, not fix.
- Cite the rule when there is one.
- Use `nit:` for taste-level.
- Avoid "you" framing for design comments.

### When the review is incomplete

Stop and ask only when the diff touches code outside the session's authorized scope ([gate §6](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#6-repository-and-account-boundaries)) — expanding scope is the operator's call. Otherwise, review and say what is missing:

- **No PR description:** review what the code shows, mark findings that depend on intent as conditional, and ask for the description.
- **A HARD FAIL check you can't evaluate** (missing toolchain, unfamiliar domain): say so, review the rest, and mark the review incomplete so a human picks up that part.
- **Several languages in the diff:** load the reviewer skill for each; route files no skill covers to the universal principles here.

## When reviews go wrong

- **Stale review** (no response >3 business days): reviewer pings once; if no response, CODEOWNER unblocks.
- **Heated thread:** take it off the PR. 5-minute call beats 30-comment argument.
- **Design disagreement:** not the reviewer's call to overrule. Escalate to CODEOWNER or curator.
- **Author pushes for merge despite open comments:** CODEOWNER decides. The reviewer isn't the merge gate alone.

## Related

- Full reference: [`workflows/code-review.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/code-review.md)
- Decomposition: [`workflows/work-decomposition.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/work-decomposition.md) — what a reviewable PR is cut from
- Language reviewer skills: `chainsafe-go-reviewer`, `chainsafe-rust-reviewer`, `chainsafe-typescript-reviewer`, `chainsafe-solidity-reviewer`
- Counterpart skill: `chainsafe-pr-author`
- Invariants: [`invariants/agent-era-invariants.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/agent-era-invariants.md)
- HARD FAIL semantics: [`operating-model/gates-and-escalation.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#8-reviewer-skill-hard-fail)
