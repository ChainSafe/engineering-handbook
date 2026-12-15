---
name: chainsafe-solidity
description: ChainSafe's preferences for designing and writing Solidity — Sygma bridge and other EVM contract work. Covers upgrade strategy, access control with multi-sig and timelocks, reentrancy posture and checks-effects-interactions, external calls and SafeERC20, bridge invariants and replay protection, storage layout, Foundry testing with fuzz and invariant tests, and slither in CI. Use when the user designs a contract or contract system, writes an ADR for Solidity work, writes or fixes Solidity, writes deploy scripts or Foundry tests, or the file in scope is .sol. Typical requests include "design a contract", "Sygma bridge architecture", "UUPS or Transparent", "upgrade strategy", "access control design", "multi-sig setup", "cross-chain replay", "write a contract", "fix this contract", "reentrancy guard", "SafeERC20", "custom error", "Foundry test", "fuzz test", "invariant test", "deploy script", "slither". Every Solidity decision is a security decision. Not for Solidity PR review (use chainsafe-solidity-reviewer).
metadata:
  type: role-workflow
  language: solidity
  role: architect-developer
  source: languages/solidity/architect.md, languages/solidity/developer.md
  authored-via: anthropic-skills:skill-creator (2026-12-14)
---

# Solidity at ChainSafe

ChainSafe's choices for designing and writing Solidity. **Every decision here is a security decision**: the reviewer, `chainsafe-solidity-reviewer`, is HARD FAIL tier. Full references: [`languages/solidity/architect.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/solidity/architect.md) and [`languages/solidity/developer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/solidity/developer.md).

## How to use this guidance

These are ChainSafe's defaults, each with a reason. They are not rules, and a better design for the system in front of you wins — take it and say so, in the ADR or `plan.md` for planned work, otherwise in your summary or PR, naming the default you departed from ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)).

The practical difference in Solidity: defaults that map to HARD FAIL checks in the reviewer — access control, upgrade safety, reentrancy posture, external calls — are blocked at review until a human clears the finding. Argue a departure from those early, in the ADR, and expect to need the strongest case. The [gates](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md) and invariants are fixed lines.

## Design

- **Tooling.** Foundry for new projects; Hardhat only where entrenched. Layout: `src/` grouped by domain (`bridge/`, `tokens/`, `governance/`), `test/`, `script/` for deploy and ops, `lib/` for vendored libraries.
- **Upgrade strategy — chosen once, binding for the contract's life.** **Immutable is the default** unless there is a concrete reason for upgradeability: it is the simplest and safest, though it locks mistakes in. Otherwise UUPS (upgrade method in the logic contract, `upgradeTo` authorized), Transparent proxy (admin/user separation), or Diamond (EIP-2535; most surface to audit). Migrating between strategies is a migration risk in itself.
- **Access control.** OpenZeppelin `AccessControl` for role-based authorization; `Ownable` only for genuinely single-owner contracts, because owner-key compromise is total compromise. Lock down `DEFAULT_ADMIN_ROLE`. **Privileged roles in production are held by a multi-sig (Safe)**; an EOA only in dev and test. **Timelocks** on upgrades and parameter changes, so stakeholders can react.
- **Reentrancy posture.** Checks-effects-interactions, rigidly: state changes before external calls. `nonReentrant` (OpenZeppelin `ReentrancyGuard`) on every external function that calls untrusted code. Pull over push for payments where reasonable.
- **External calls.** Every call's failure modes are addressed (revert, wrong return value, reentrancy). ETH goes out via `.call{value: amount}("")` with the result checked, not `.transfer`/`.send`. ERC-20s go through OpenZeppelin `SafeERC20`, which normalizes non-standard tokens; use `safeIncreaseAllowance`/`safeDecreaseAllowance` to avoid the approval race.
- **Bridges (Sygma).** State which cross-chain invariant the bridge maintains; replay protection through nonces, domain separators, or both; the failure mode when destination delivery fails or is censored; how signer-set rotation and slashing propagate.
- **Libraries over custom code.** OpenZeppelin for standard tokens and access primitives; Solady or Solmate where gas matters *and* audit capacity backs gas-tuned code. No custom math reimplementing audited primitives; `assembly` only with an inline justification.

### ADR checklist for Solidity work

Upgrade strategy and why; access-control model (roles, granting, renouncing, multi-sig vs EOA); external-call surface and reentrancy posture; storage layout (slot map and gap pattern if upgradeable); audit plan (when, by whom, recurring or pre-deploy); test commitments (unit, fuzz, invariant, formal verification); invariants affected, linked into `.invariants` ([framework](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/invariants-framework.md)).

## Implementation

- **Pin the compiler exactly** (`pragma solidity 0.8.24;`, or the project's chosen version), never a floating `^0.8.0`. SPDX identifier on every file; named imports only.
- **Custom errors** with structured arguments rather than `require` strings.
- **Storage.** `immutable` for constructor-set values, `constant` for compile-time values. Upgradeable contracts document their storage layout and reserve `__gap` slots; a layout change ships with a layout diff.
- **Never** `tx.origin` for authorization, and no unbounded loops over caller-controlled data (gas griefing).
- **Tests (Foundry).** Unit tests in `test/*.t.sol`, fuzz tests, invariant tests for properties that must always hold, differential tests against a reference implementation, mainnet-fork tests for integrations with deployed contracts. For security-critical code 100% line coverage is necessary, not sufficient — fuzz and invariant tests are expected.
- **Static analysis.** slither in CI, with any muted finding carrying `// slither-disable-next-line <detector> reason: ...`; mythril for symbolic execution on critical contracts; solhint for style.

## Verify

Run what the project's CI runs; the usual baseline is:

```
forge build
forge test -vvv
forge coverage          # threshold, typically 95%+ for security-critical code
forge snapshot --check  # gas regressions
slither .
solhint 'src/**/*.sol'
```

Mainnet-fork tests run on a schedule. If you cannot run these, say so in your summary.

## Related

- Review: `chainsafe-solidity-reviewer` (HARD FAIL tier).
- Workflow: `chainsafe-research-plan-implement` for planned work.
- Idioms and gotchas: [`languages/solidity/idioms.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/solidity/idioms.md), [`languages/solidity/gotchas.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/solidity/gotchas.md).
