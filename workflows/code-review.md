# Code Review

Two modes — review of an agent's output by a human operator, and review of a PR (human-authored or agent-authored) by an agent. The principles overlap; the failure modes do not.

> **In one line:** Code review is the last reliable gate before the work becomes everyone's problem. Both reviewer modes exist to keep that gate honest.

## Universal principles

These apply to either reviewer mode.

- **Approve when the change improves overall code health.** "Perfect" isn't the bar. Forward progress against current quality is.
- **Technical facts and data overrule opinions and personal preferences.** If two designs are equally valid, respect the author's choice.
- **Evidence first, then convention.** Where the question is taste rather than evidence: established codebase conventions beat personal preference, and the style guide is the default when the codebase is silent; when the codebase and the style guide conflict, follow the team's documented strategy. None of these outranks a demonstrated failure — or a demonstrated better approach. Reviewer and author are peers; see the [collaborator contract](../operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys).
- **Prefix nits.** Comments that are preference, taste, or teaching get prefixed `nit:` so the author knows they can ignore them.
- **Note the good things.** Reviews skewed toward only-mistakes train authors to be defensive. Call out what worked, with why.

What to look for, on either mode:

- **Design.** Do the pieces fit? Does this change belong here, or in a library? Readability beats DRY.
- **Functionality.** Does the code do what the author intended? Is what was intended actually good for end-users *and* future developers reading this code?
- **Complexity.** Especially over-engineering. The right code solves the problem you have now, not the problem you might have in two years.
- **Naming.** Long enough to communicate, short enough to read.
- **Comments.** Explain *why*, not *what*. Exceptions: regex, hard-to-understand algorithms — *what* is desirable there.
- **Every line.** Look at every human-written line you've been assigned. Skim is not review.
- **Context.** Sometimes pulling the branch and reading it in place beats scrolling the GitHub diff.
- **Size.** Can you review this in one focused pass? A PR should close one bite-sized issue ([`work-decomposition.md`](./work-decomposition.md)). If it doesn't, that is a finding — see below.

### Reviewing an oversized PR

Size is the first thing to check, because it determines whether the rest of the review is real. A PR you cannot hold in your head produces either a rubber stamp or a defensive block, and both are failures.

- **Send it back before reviewing it.** "This closes three issues; please split into three PRs" is a complete and legitimate first review. It costs the author less than a review you couldn't do properly.
- **Unless it carries a recorded approval.** An `Oversized PR approved by @operator: <reason>` line in the description means the call was already made. Review it on the merits — and if the reason doesn't hold up, say so.
- **Check the exemptions are clean.** Renames, deletions, generated code, and lockfile bumps may be large, but only if that's *all* they are. A logic change hiding inside a 4,000-line regeneration is the thing this rule exists to catch.
- **Never approve a large PR you skimmed.** If you don't have the time, say you don't have the time. Blind approval is worse than a slow review.

This is [gate §10](../operating-model/gates-and-escalation.md#10-oversized-or-multi-concern-changes); the author's side of it is in [`pr-authoring.md`](./pr-authoring.md#when-a-pr-has-to-be-bigger).

## Speed of review

Speed matters. A slow review means:

- The author starts something else, loses context.
- Feedback arrives mid-other-task; context-switch tax for both sides.
- The reviewer's own context decays.

Default service level: **review within one business day** of being requested. If you can't, say so and propose when you can. If you're on a critical path the author is blocked on, drop other work for it.

This applies to agent reviewers too — agents that "review eventually" defeat the purpose.

## Mode (a) — Operator reviewing an agent's output

Most ChainSafe PRs in the v2 era have an agent in the author chair. The operator is reviewing a diff drafted by an AI under their own (or another operator's) supervision. This mode has its own failure surface.

### What to verify

- **The plan matches the diff.** If the PR links a `plan.md`, the diff should be that plan and nothing more. Drift between plan and code is the most common quiet failure.
- **Fabrication.** Imports that don't exist, functions called with wrong signatures, references to handbook pages that aren't there. Agents fabricate plausibly; verify the references.
- **Silent scope creep.** Files in the diff that weren't in the original plan. The PR description should name each one with a reason. Missing reason → ask.
- **Collapsed decomposition.** The plan named several issues; the agent shipped them as one PR. This is the most common way an agent produces an unreviewable diff while staying technically in scope — every file was authorized, but the slicing wasn't. Send it back to the plan.
- **Over-eager refactor.** Agents like to "improve while passing through." Each unrelated improvement is its own PR.
- **Generic comments.** Comments that restate what the code does instead of why. Agents add these by default; cut them.
- **Test theatre.** Tests that exercise the code without actually checking behavior — e.g., asserting that a function was called rather than asserting on its effect. Read the test bodies, not just the test names.
- **Type laxity.** `any`, `unknown`, untyped returns, missing error handling. The agent may have taken shortcuts the operator didn't authorize.
- **Undeclared operational contract.** A diff that adds or changes env vars, config keys, secrets, schema/migrations, ports, or a public signature without a matching **Operational impact** declaration. This is the change that becomes Infra's problem later — [Engineering Invariant 8](../invariants/engineering-invariants.md#8-a-change-carries-its-operational-contract).
- **Unflagged departures.** A departure from a handbook guideline is fine when it is named and argued (in `plan.md` or the PR); a silent one is a finding.

When you challenge the agent's work, expect a peer's answer: it defends what it can support with evidence and concedes what it can't. An agent that reverses itself on tone alone, or digs in without evidence, is failing the contract either way.

### When to demand a re-plan vs. accept

- **Re-plan.** If the diff drifted materially from the linked plan; if the agent made design choices the operator hadn't approved; if the diff includes unrelated changes; if fabrication is present; if the diff collapsed several planned issues into one. Don't patch — go back to the plan.
- **Accept with notes.** Minor issues that don't change the shape of the change. The author updates and you approve.
- **Reject entirely.** The change is in the wrong direction. Close the PR; reopen with a fresh plan once the direction is right.

### What you (the operator) cannot delegate

- The decision to merge.
- The judgment call on whether HARD FAIL findings from reviewer skills are properly addressed.
- The sign-off that the audit trail is sufficient — that someone reading this PR in six months can reconstruct what was decided and why.

## Mode (b) — Agent reviewing a PR

Agents can be effective code reviewers when configured well. The shape:

### Checklist

- Check size and scope first: does the PR close exactly one issue, and can it be reviewed in one pass? Flag before spending review effort on the contents.
- Confirm an oversized PR carries a recorded operator approval; flag its absence as a [gate §10](../operating-model/gates-and-escalation.md#10-oversized-or-multi-concern-changes) finding.
- Run lint/type-check/test against the branch; report failures.
- Diff against the linked plan or spec; flag deviations.
- Apply the language reviewer for each language in the diff (when one exists in [`../languages/<lang>/reviewer.md`](../languages/)).
- Check for the PR-description completeness (what changed, why, acceptance criteria, **operational impact**, AI declaration if applicable, scope drift flags). Flag env-var / config / schema / public-signature changes that aren't declared.
- Verify references are real (no fabricated imports, function names, or handbook links).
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

### What to flag vs. what to fix in place

- **Flag, do not fix:** design choices, complexity concerns, naming, anything subjective. The author owns the change; the reviewer flags concerns.
- **Suggest, with a code suggestion attached:** trivial nits (typos, lint, formatting). Use GitHub's suggestion feature so the author can apply with one click.
- **Never fix and push to the author's branch** without explicit operator authorization. The agent is reviewing, not co-authoring.

### How to phrase comments

- Lead with the concern, not the fix. "This function loads N+1 queries when iterating users." Then optional: "Consider preloading via JOIN."
- Cite the rule when there is one. "Per `agent-era-invariants.md` §1, the diff should not touch `auth/middleware.ts`. Was this scope-extended?"
- Use `nit:` for taste-level comments so the author can ignore them.
- Avoid "you" framing for design comments; use "this function" / "this approach." Keeps the focus on the code.

### When the review is incomplete

Stop and ask only when the diff touches code outside the session's authorized scope ([gate §6](../operating-model/gates-and-escalation.md#6-repository-and-account-boundaries)) — expanding scope is the operator's call. Otherwise, review and say what is missing:

- **No PR description:** review what the code shows, mark findings that depend on intent as conditional, and ask for the description.
- **A HARD FAIL check you can't evaluate** (missing toolchain, unfamiliar domain): say so, review the rest, and mark the review incomplete so a human picks up that part.
- **Several languages in the diff:** load the reviewer skill for each; route files no skill covers to the universal principles here.

When a part of the review is left to a human, the agent says so and asks the operator to expand scope, bring in a human reviewer, or close the PR.

## When reviews go wrong

- **Stale review** (author hasn't responded in >3 business days, reviewer hasn't followed up): reviewer pings author once; if no response, defer to CODEOWNER for unblocking.
- **Heated thread**: take it off the PR. A 5-minute call or thread DM beats a 30-comment GitHub argument.
- **Disagreement on design**: not the reviewer's call to overrule. Escalate to CODEOWNER or curator. Do not approve under protest; do not block indefinitely.
- **Author requests merge despite open comments**: reviewer pushes back; if pushed past, CODEOWNER decides. The reviewer is not the merge gate alone — the merge process is.

## Related

- [`pr-authoring.md`](./pr-authoring.md) — the author's counterpart to this page.
- [`work-decomposition.md`](./work-decomposition.md) — epic / milestone / bite-sized issue breakdown; what a reviewable PR is cut from.
- [`../invariants/agent-era-invariants.md`](../invariants/agent-era-invariants.md) — §1 (scope), §2 (no fabrication), §7 (HARD FAIL), §8 (audit trail) all show up in review.
- [`../operating-model/gates-and-escalation.md`](../operating-model/gates-and-escalation.md#8-reviewer-skill-hard-fail) — HARD FAIL handling.
- [`../languages/`](../languages/) — language-specific reviewer skills extend this with language-aware checks.
