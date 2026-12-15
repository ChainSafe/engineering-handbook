# Daml Reviewer

Language-specific review for Daml PRs. Per [reviewer-severity tier table](../../operating-model/gates-and-escalation.md#8-reviewer-skill-hard-fail), Daml is security-critical: this reviewer emits **HARD FAIL** findings for ledger invariants, authorization correctness, upgrade safety, and privacy violations. Override is explicit and logged in the PR with `Override: HARD FAIL <id> for reason <reason>` per [agent-era invariant §7](../../invariants/agent-era-invariants.md#7-no-bypass-of-reviewer-skill-hard-fail-findings).

> **In one line:** Authorization, atomicity, upgrade safety, privacy. HARD FAIL stops the PR until a CODEOWNER signs off on the override.

Authoritative references for these checks live in the [Canton docs](https://docs.canton.network): [Authorization Model](https://docs.canton.network/appdev/modules/m3-authorization), [Upgrade Compatibility](https://docs.canton.network/appdev/modules/m6-upgrade-compatibility), [Security Best Practices](https://docs.canton.network/appdev/modules/m7-security). ChainSafe's own [`daml-autopilot`](https://daml-autopilot.chainsafe.io) (Daml Reason) can pre-extract the authorization model from the diff as a review aid — but it **informs, it does not approve**. The reviewer still decides; HARD FAIL findings are resolved or overridden by a human CODEOWNER, never by a tool. See [`developer.md`](./developer.md).

## Severity tier

**HARD FAIL.** Override path is explicit and audit-logged. The agent does not push through; the operator does, in writing.

## HARD FAIL checks (reviewer refuses LGTM until resolved or explicitly overridden)

### Authorization

- **Signatory set on a template grants authority to any party** that shouldn't have it. Signatories are creation authorizers; mis-naming opens the contract to forged creation.
- **Controller of a consuming choice is not a signatory or observer** in a way that creates authorization-chain confusion. Verify the controller can actually authorize the choice.
- **`exerciseByKey` or `fetchByKey`** patterns that bypass authorization checks. The key-based variants still respect signatory authorization; misuse here is a security finding.
- **Missing `ensure` clauses** on templates where invariants should be enforced at creation time.
- **`canActAs`/`canReadAs`** delegation that broadens authority beyond what the design intended.

### Atomicity

- **Workflow split across choices where atomicity was required.** Intermediate state visible on the ledger; an attacker could exploit the partial commit.
- **Long-running choice with multiple side-effects** where partial commit semantics aren't documented.
- **Choices that depend on external oracle state** read at submission time without ledger-time bounds — submission-vs-record-time confusion.

### Upgrade safety

Template changes that ship to an existing ledger follow Smart Contract Upgrade (SCU) rules — see [Upgrade Compatibility](https://docs.canton.network/appdev/modules/m6-upgrade-compatibility). The upgrade is declared in `daml.yaml`: the new package version names the previous DAR in its `upgrades:` field, and the compiler checks compatibility at build time.

- **Deployed template changed without an upgrade path.** No `upgrades:` entry, or no upgrade checks in CI (`dpm upgrade-check`, tests exercising v1 contracts under v2 — see [`developer.md`](./developer.md)). A new package name or a dropped `upgrades:` entry that sidesteps the compiler check, without a migration plan, is the same finding.
- **Breaking change to a deployed template** — removing a field, choice, template, variant constructor or interface instance; changing a field's type; changing an interface definition. The SCU compiler rejects these. Deprecate a choice instead (body `abort "Deprecated."`).
- **New field that is not `Optional`** on a template, choice argument, or record return type. Existing contracts read added fields as `None`.
- **Signatory or observer expressions changed** so they compute a different result for existing contracts — transactions on those contracts abort.
- **`ensure` tightened.** It is re-evaluated on fetch and exercise, so existing contracts that fail the new predicate become unusable.
- **Template retired with `ensure False`** without a plan for its existing contracts, which become unarchivable.
- **Key structure changes.** Keys are part of the ledger identity; changing them migrates nothing automatically.
- **Package version not bumped** when the template surface changed.

### Privacy

- **Observer set widened beyond design intent.** A new `observer` clause that adds parties without an explicit "why" is leaking visibility.
- **`delegate`/`disclose`** patterns that broaden the implicit visibility surface.
- **Sub-transaction visibility holes** — a private sub-choice that exposes data to a non-stakeholder when fetched.

### Determinism

- **Non-deterministic operations in a choice body** — anything that depends on submission timing, oracle state read mid-choice, or external I/O. Daml choices must be deterministic; non-determinism breaks the ledger.

### Canton-specific (for Canton-deployed contracts)

- **Cross-domain workflow without explicit synchronizer choice** when the contract participates in multiple domains.
- **Sequencer back-pressure assumptions** that don't survive the actual deployment topology.
- **Mediator response time assumptions** baked into the contract logic without justification.

## SOFT WARNING checks (flag, don't block)

- Style and naming.
- Performance optimizations that don't affect correctness.
- Test scenario coverage gaps in non-critical paths.
- Documentation thinness on templates.

## Audit-readiness checklist

A merged Daml PR for production work should be audit-ready:

- [ ] Spec or design doc linked.
- [ ] Threat model named — what's the attacker capability, what's the asset, what's the trust boundary.
- [ ] Scenario / script tests covering happy path + failure modes + authorization edge cases.
- [ ] Privacy review: party-by-party check of what each party can see at each ledger state.
- [ ] Upgrade plan documented — how this version is migrated from the previous, how it's upgraded to the next.
- [ ] Coverage threshold met (project-specific).
- [ ] If Canton-deployed: deployment script and domain governance coordination.

Authoritative references for the above: [Authorization Model](https://docs.canton.network/appdev/modules/m3-authorization), [Upgrade Compatibility](https://docs.canton.network/appdev/modules/m6-upgrade-compatibility), [Upgrade Limitations](https://docs.canton.network/appdev/modules/m6-limitations), [Testing Upgrades](https://docs.canton.network/appdev/modules/m6-testing-upgrades), [Security Best Practices](https://docs.canton.network/appdev/modules/m7-security).

## Verify by running

Reading finds plausible problems; running finds real ones. Before writing findings, run what the project runs — its CI workflow, Makefile or package scripts take precedence over this list:

- the project's Daml Script tests (`daml test`, or the `dpm` equivalent the project uses)
- `dpm upgrade-check` and the tests that exercise v1 contracts under v2, for any change to a deployed template
- the [`canton-ci`](https://github.com/ChainSafe/canton-ci) checks the repo runs

Report what ran and what it returned. If you could not run something (no toolchain, no network, no permission), say so: the review is then read-only, and its findings are traced, not verified.

## When the review is incomplete

Stop and ask only when the diff touches code outside the session's authorized scope ([gate §6](../../operating-model/gates-and-escalation.md#6-repository-and-account-boundaries)) — expanding scope is the operator's call. Otherwise, review and say what is missing:

- **Files in other languages or config** (CI, docs, build files): not a reason to stop. Review the Daml files; route the rest to the matching reviewer skill or `chainsafe-code-review`.
- **No PR description:** review what the code shows, mark findings that depend on intent as conditional, and ask for it.
- **No threat model in the PR description:** review what the code shows, mark the review incomplete for audit-readiness, and ask for it.
- **A deployed template changed without an upgrade strategy, an observer set widened without justification, or a signatory set changed without a security review:** HARD FAIL findings, not reasons to refuse. Report them and escalate to a Daml CODEOWNER.

## Override mechanics

Per [agent-era invariant §7](../../invariants/agent-era-invariants.md#7-no-bypass-of-reviewer-skill-hard-fail-findings):

1. Reviewer skill emits finding with unique identifier.
2. Operator (CODEOWNER) reviews and decides to override.
3. PR description gets `Override: HARD FAIL <id> for reason <reason>` line.
4. Audit log entry (CHANGELOG or equivalent) records the override.
5. Override reviewed in post-merge cycle.

The agent does not override on the operator's behalf. The operator types the override line themselves.

## Phrasing

- Lead with concern and severity: "**HARD FAIL — authorization.** This `choice Withdraw` has `controller alice` but `alice` is not a signatory or observer. The authorization chain is unclear; the choice can't be exercised by `alice` and probably shouldn't be."
- Cite the rule: "Per [Daml reviewer §authorization](#authorization)."
- Reference Canton context where applicable.

## Related

- [`architect.md`](./architect.md), [`developer.md`](./developer.md), [`idioms.md`](./idioms.md), [`gotchas.md`](./gotchas.md).
- Upstream: [Canton Network Docs](https://docs.canton.network) — authoritative authorization, upgrade, and security references.
- [`../../workflows/code-review.md`](../../workflows/code-review.md).
- [`../../operating-model/gates-and-escalation.md`](../../operating-model/gates-and-escalation.md#8-reviewer-skill-hard-fail) — HARD FAIL gate mechanics.
- [`../../invariants/agent-era-invariants.md`](../../invariants/agent-era-invariants.md#7-no-bypass-of-reviewer-skill-hard-fail-findings).
