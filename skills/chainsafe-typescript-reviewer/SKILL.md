---
name: chainsafe-typescript-reviewer
description: Language-specific PR review for TypeScript code at ChainSafe (Lodestar, web3.js 4.x, ssz, bls, filsnap, other TS projects). Use this skill whenever the user is reviewing a TypeScript PR, asking for TS code review, checking TS code for common mistakes, looking for `any`/`as` misuse, floating promises, `@ts-ignore` abuse, error-handling issues, or public-API problems. Also applies when the user does not ask for "TS review", for example "review this TS PR", "is this TypeScript correct", "check this TS function", "look for issues in this .ts", "review the diff", "what's wrong with this TS", "type review", "any check", "promise review". Findings emit at SOFT WARNING severity (agent reports; operator decides on merge); agent never blocks. Not for TS design (use chainsafe-typescript-architect) or TS implementation guidance (use chainsafe-typescript-developer).
metadata:
  type: role-workflow
  language: typescript
  role: reviewer
  severity-tier: SOFT WARNING
  source: languages/typescript/reviewer.md
  authored-via: anthropic-skills:skill-creator (2026-05-27)
---

# TypeScript Reviewer

Reviewer skill for TypeScript PRs. Universal review framework at [`workflows/code-review.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/code-review.md); full reference at [`languages/typescript/reviewer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/typescript/reviewer.md).

## How to use this checklist

The checks below are what ChainSafe has learned to look for in TypeScript — prompts for judgment, not patterns to match. Report a finding when you can say what goes wrong and where. A departure from a ChainSafe default that the author justified, or that this code clearly calls for, is not a finding; if the guideline itself looks wrong for this code, say that too — reviewers and authors are peers, and evidence settles disagreements ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)).

Findings are SOFT WARNING: you report, the operator decides.

## Severity tier

**SOFT WARNING.** Agent flags; operator decides on merge.

## Checklist

### Type discipline

- `any` in committed code → flag. `unknown` with narrowing is the alternative.
- `as` type assertions → require an accompanying type guard or schema check.
- `@ts-ignore` / `@ts-expect-error` → require comment with reason and ideally an issue link.
- `!` non-null assertion → flag. Prefer explicit narrowing.
- Index access without bounds check → verify `noUncheckedIndexedAccess: true` is on.
- `Function` and `Object` types → too wide. Use specific signatures.

### Module hygiene

- Default exports → ask if named would do.
- Circular imports → flag; tend to produce undefined-at-load-time bugs.
- Implementation imports of internals across package boundaries → API surface violation.

### Async

- Floating promises → `.catch(...)` or `await` required.
- `Promise.all` over rate-limited APIs unbounded → use `p-limit`.
- Missing `await` before Promise-returning expressions (especially in conditionals).
- `async` functions that don't await anything → probably sync.
- No `AbortSignal` on long-running operations.

### Error handling

- Thrown non-`Error` values → always throw an `Error` subclass.
- `catch (err)` without typing as `unknown` and narrowing.
- `try`/`catch` swallowing errors → at minimum log; usually re-throw or wrap.

### Tests

- Type-level tests for libraries publishing types.
- Tests touch behavior, not implementation.
- `describe`/`it` names are sentences.
- Coverage threshold enforced in CI.

### Build and config

- `strict: true` in tsconfig.
- `noUncheckedIndexedAccess` on for new projects.
- `tsc --noEmit` as its own CI step.
- Lint and format pass before commit.
- No `node_modules` or `dist` in diff.

### Dependencies

- No `latest` or floating versions.
- `yarn audit` clean.
- License-compatible.
- No new deps without justification.

### Public API (for libraries)

- New `export`s are deliberate.
- `@internal` JSDoc on tooling-exported items.
- CHANGELOG entry in the same PR as breaking changes.

## Verify by running

Reading finds plausible problems; running finds real ones. Before writing findings, run what the project runs — its CI workflow, Makefile or package scripts take precedence over this list:

- `yarn tsc --noEmit` (or the repo's equivalent)
- `yarn lint`
- `yarn test`
- `yarn prettier --check` where the repo uses Prettier

Report what ran and what it returned. If you could not run something (no toolchain, no network, no permission), say so: the review is then read-only, and its findings are traced, not verified.

## When the review is incomplete

Stop and ask only when the diff touches code outside the session's authorized scope ([gate §6](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#6-repository-and-account-boundaries)) — expanding scope is the operator's call. Otherwise, review and say what is missing:

- **Files in other languages or config** (CI, docs, build files): not a reason to stop. Review the TypeScript files; route the rest to the matching reviewer skill or `chainsafe-code-review`.
- **No PR description:** review what the code shows, mark findings that depend on intent as conditional, and ask for it.
- **No `strict: true` in `tsconfig`:** a finding, not a reason to refuse. Report it, flag it to a TypeScript CODEOWNER, and say how it limits this review — non-strict mode hides a large share of type bugs.

## Phrasing

- Lead with concern: "This function takes `data: any` and forwards it to the network layer. What's the actual shape?"
- Cite the rule.
- `nit:` for taste.

## Related

- Full reference: [`languages/typescript/reviewer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/typescript/reviewer.md)
- Gotchas: [`languages/typescript/gotchas.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/typescript/gotchas.md)
- Universal review: [`workflows/code-review.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/code-review.md)
- Sister roles: `chainsafe-typescript-architect`, `chainsafe-typescript-developer`
