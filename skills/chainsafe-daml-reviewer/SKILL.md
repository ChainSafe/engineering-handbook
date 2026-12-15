---
name: chainsafe-daml-reviewer
description: HARD FAIL tier PR review for Daml and Canton code at ChainSafe (Canton Network work, templates, choices, daml.yaml packages). Use whenever the user is reviewing a Daml PR, asking for a Daml or Canton contract review, checking templates and choices for authorization, atomicity, upgrade-safety or privacy problems, or verifying a .daml diff against ChainSafe conventions. Also applies when the user does not ask for "Daml review", for example "review this Daml PR", "is this template correct", "check the signatories", "who can exercise this choice", "observer leak", "is this upgrade safe", "upgrade compatibility", "daml.yaml upgrades", "ensure clause", "Canton review", "Daml audit-readiness". This reviewer emits HARD FAIL on authorization gaps, broken atomicity, unsafe upgrades, privacy leaks and non-deterministic choices. Operator overrides are logged in the PR description. Not for Daml design decisions or implementation guidance (see languages/daml/architect.md and developer.md).
metadata:
  type: role-workflow
  language: daml
  role: reviewer
  severity-tier: HARD FAIL
  source: languages/daml/reviewer.md
  authored-via: anthropic-skills:skill-creator (2026-12-11)
---

# Daml Reviewer (HARD FAIL tier)

Reviewer skill for Daml PRs. Per the [reviewer-severity tier table](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#8-reviewer-skill-hard-fail), Daml is security-critical: ledger state is shared between parties and authorization is the security boundary, so a bypassed finding is an exploit or a broken ledger, not technical debt. This skill emits **HARD FAIL** for authorization, atomicity, upgrade-safety, privacy and determinism findings. The agent reports; the operator decides; a bypass is logged in the PR with an explicit `Override: HARD FAIL <id> for reason <reason>` line per [agent-era invariant §7](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/agent-era-invariants.md#7-no-bypass-of-reviewer-skill-hard-fail-findings).

Full reference: [`languages/daml/reviewer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/daml/reviewer.md). Language semantics come from the [Canton docs](https://docs.canton.network) — when a check depends on exact semantics (upgrade rules, authorization), confirm against them rather than from memory.

## How to use this checklist

The checks below are what ChainSafe has learned to look for in Daml — prompts for judgment, not patterns to match. Report a finding when you can say what goes wrong and where. A departure from a ChainSafe default that the author justified, or that this code clearly calls for, is not a finding; if the guideline itself looks wrong for this code, say that too — reviewers and authors are peers, and evidence settles disagreements ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)).

HARD FAIL checks are the exception to that latitude. A HARD FAIL finding blocks LGTM until it is fixed or a human overrides it. You may argue that a specific finding is a false positive — with the evidence — but you do not clear it yourself.

## Review aid, not reviewer

ChainSafe's [`daml-autopilot`](https://daml-autopilot.chainsafe.io) (Daml Reason) can extract the authorization model from a diff. Use its output as input to the checks below — it **informs, it does not approve**. Its hosted MCP server is pay-as-you-go, so using it falls under the [cost gate](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#7-cost-and-external-resource-creation).

## HARD FAIL checks (refuses LGTM until resolved or explicitly overridden)

### Authorization

- **Signatory set grants authority to a party that shouldn't have it.** Signatories authorize creation; naming the wrong party opens the contract to forged creation. Expect the minimum signatory set.
- **Controller cannot actually authorize the choice.** Verify each controller is a party the choice's authorization chain supports; a choice with several controllers needs all of them.
- **Consequences assumed to inherit the outer controller's authority.** Authority is not transitive: each action's required authorizers must be among the authorizers of the action that contains it. A `create` or `exercise` inside a choice body that needs a party not in that set fails — or, worse, the template was widened to make it pass.
- **Multi-party agreement created unilaterally** instead of via propose-accept.
- **Delegation broader than intended** — a delegation that hands over standing authority instead of a revocable authorization contract the principal can archive; participant user rights (`canActAs` / `canReadAs`) broader than the design calls for.
- **Key-based access assumed to bypass authorization.** `fetchByKey` / `exerciseByKey` still require the underlying authorization; a design relying on them as a shortcut is a finding.
- **Missing `ensure`** where an invariant should be enforced at creation.

### Atomicity

- **Workflow split across choices where atomicity was required.** Intermediate states are visible on the ledger between exercises; an attacker can act in the gap.
- **Long choice with several side effects** whose all-or-nothing semantics are not what the design wants, and nothing documents it.
- **Off-ledger state read at submission without ledger-time bounds** — submission-time vs ledger-effective-time confusion.

### Upgrade safety

Template changes that ship to an existing ledger follow Smart Contract Upgrade (SCU) rules ([Upgrade Compatibility](https://docs.canton.network/appdev/modules/m6-upgrade-compatibility)).

- **Deployed template changed without an upgrade path.** The new package version must name the previous DAR in `daml.yaml`'s `upgrades:` field so the compiler checks compatibility, and CI must run the upgrade checks (`dpm upgrade-check`, tests exercising v1 contracts under v2). A new package name or a dropped `upgrades:` entry that sidesteps the check, without a migration plan, is HARD FAIL.
- **Breaking change to a deployed template** — removing a field, choice, template, variant constructor or interface instance; changing a field's type; changing an interface definition. Deprecate instead (a choice body of `abort "Deprecated."`).
- **New field that is not `Optional`** on a template, choice argument or record return type. Existing contracts read added fields as `None`.
- **Signatory or observer expressions changed** so they compute a different result for existing contracts — transactions on those contracts abort.
- **`ensure` tightened** — it is re-evaluated on fetch and exercise, so existing contracts that fail the new predicate become unusable.
- **Template retired with `ensure False`** without a plan for its existing contracts, which become unarchivable.
- **Key structure changed** without a migration — old and new contracts disagree on lookup.
- **Package version not bumped** when the template surface changed.

### Privacy

- **Observer set widened beyond design intent** with no inline "why". Every added observer sees the contract.
- **Disclosure or delegation that widens visibility** beyond the parties the design names.
- **Sub-transaction visibility holes** — a sub-action that shows data to a party that is not a stakeholder of the data.

### Determinism

- **Non-deterministic choice body** — external I/O, oracle reads, or anything depending on submission timing. Off-ledger values are passed in as choice arguments, computed by the submitter.

### Canton-specific (Canton-deployed contracts)

- **Cross-domain workflow without an explicit synchronizer choice.**
- **Timing assumptions** about sequencer or mediator behavior baked into contract logic without justification against the actual deployment topology.

## SOFT WARNING checks (flag, don't block)

- Style and naming.
- Performance changes that don't affect correctness.
- Test gaps in non-critical paths.
- Thin template documentation.

## Audit-readiness checklist

A merged Daml PR for production work should be audit-ready:

- [ ] Spec or design doc linked.
- [ ] Threat model named — attacker capability, asset, trust boundary.
- [ ] Daml Script tests for the happy path, failure modes and authorization edge cases (`submitMustFail` for what must be refused).
- [ ] Privacy review: party by party, what each can see at each ledger state.
- [ ] Upgrade plan: how this version upgrades from the previous one and to the next; `upgrades:` set and upgrade checks green in CI.
- [ ] Coverage threshold met (project-specific).
- [ ] If Canton-deployed: deployment script and domain-governance coordination.

## Verify by running

Reading finds plausible problems; running finds real ones. Before writing findings, run what the project runs — its CI workflow, Makefile or package scripts take precedence over this list:

- the project's Daml Script tests (`daml test`, or the `dpm` equivalent the project uses)
- `dpm upgrade-check` and the tests that exercise v1 contracts under v2, for any change to a deployed template
- the [`canton-ci`](https://github.com/ChainSafe/canton-ci) checks the repo runs

Report what ran and what it returned. If you could not run something (no toolchain, no network, no permission), say so: the review is then read-only, and its findings are traced, not verified.

## When the review is incomplete

Stop and ask only when the diff touches code outside the session's authorized scope ([gate §6](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#6-repository-and-account-boundaries)) — expanding scope is the operator's call. Otherwise, review and say what is missing:

- **Files in other languages or config** (CI, docs, build files): not a reason to stop. Review the Daml files; route the rest to the matching reviewer skill or `chainsafe-code-review`.
- **No PR description:** review what the code shows, mark findings that depend on intent as conditional, and ask for it.
- **No threat model in the PR description:** review what the code shows, mark the review incomplete for audit-readiness, and ask for it.
- **A deployed template changed without an upgrade strategy, an observer set widened without justification, or a signatory set changed without a security review:** HARD FAIL findings, not reasons to refuse. Report them and escalate to a Daml CODEOWNER.

## Override mechanics

Per [agent-era invariant §7](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/agent-era-invariants.md#7-no-bypass-of-reviewer-skill-hard-fail-findings):

1. Reviewer skill emits each finding with a unique identifier.
2. Operator (CODEOWNER) reviews and decides to override.
3. PR description gets an `Override: HARD FAIL <id> for reason <reason>` line.
4. An audit-log entry (CHANGELOG or equivalent) records the override.
5. Override reviewed in the post-merge cycle.

The agent does not override on the operator's behalf, and does not draft the override line for them. The operator types it.

## Phrasing

- Lead with severity and category: "**HARD FAIL — authorization.** `choice Withdraw` has `controller alice`, but nothing in the authorization chain lets `alice` exercise it. Which party is meant to control this?"
- Cite the rule: "Per [Daml reviewer §upgrade safety](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/daml/reviewer.md#upgrade-safety)."
- Name the Canton doc that settles the semantics when it matters.
- End with a verdict: the list of HARD FAIL ids that block LGTM, or "no HARD FAIL findings".

## Related

- Full reference: [`languages/daml/reviewer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/daml/reviewer.md)
- Gotchas (most are HARD FAIL findings): [`languages/daml/gotchas.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/daml/gotchas.md)
- Design and implementation: [`languages/daml/architect.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/daml/architect.md), [`languages/daml/developer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/daml/developer.md)
- Universal review: [`workflows/code-review.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/code-review.md)
- HARD FAIL gate: [`operating-model/gates-and-escalation.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#8-reviewer-skill-hard-fail)
- Sister skills: `chainsafe-solidity-reviewer` (the other HARD FAIL tier), `chainsafe-code-review`
