---
name: chainsafe-typescript
description: ChainSafe's preferences for designing and writing TypeScript — Lodestar, web3.js, ssz, bls, filsnap and other TS projects. Covers Yarn workspaces, the strict tsconfig baseline, ESM, branded types, runtime validation at boundaries, Error subclasses, AbortSignal cancellation, readonly data, Vitest, the shared ESLint config and CI. Use when the user designs a TS package or monorepo, writes an ADR for TS work, writes or fixes TypeScript, sets up TS tooling or tests, or the file in scope is .ts or .tsx. Typical requests include "design a TS package", "new TS project", "Lodestar architecture", "monorepo setup", "ESM or CJS", "tsconfig strict baseline", "branded types", "write a TS function", "fix this TypeScript", "type this response", "zod or type guard", "test this with Vitest", "eslint config", "TS CI setup". Not for TypeScript PR review (use chainsafe-typescript-reviewer).
metadata:
  type: role-workflow
  language: typescript
  role: architect-developer
  source: languages/typescript/architect.md, languages/typescript/developer.md
  authored-via: anthropic-skills:skill-creator (2026-12-14)
---

# TypeScript at ChainSafe

ChainSafe's choices for designing and writing TypeScript. Standard practice — `async`/`await`, no floating promises, `Promise.all` vs `allSettled`, discriminated unions, `satisfies`, type predicates — is assumed and not repeated here. Full references: [`languages/typescript/architect.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/typescript/architect.md) and [`languages/typescript/developer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/typescript/developer.md).

## How to use this guidance

These are ChainSafe's defaults, each with a reason. They are not rules. When the project's own conventions differ, or you have evidence that another approach is better for the code in front of you, take it and say so — in the ADR or `plan.md` for planned work, otherwise in your summary or PR, naming the default you departed from ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)). The project's linters and CI are the ground truth for style. Only the [gates](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md) and invariants are fixed lines.

## Design

- **Monorepo: Yarn workspaces**, version pinned in the root `packageManager` field and enabled with `corepack enable`; `"workspaces": ["packages/*"]`. Each package has its own `package.json`, `src/`, `test/` and `tsconfig.json`; shared ESLint, Prettier and base tsconfig live at the root. Builds via `tsc -b` with project references, or a bundler. `lerna` is deprecated at ChainSafe. Template: [ChainSafe/yarn-workspaces-typescript-template](https://github.com/ChainSafe/yarn-workspaces-typescript-template).
- **Strictness floor:** `"strict": true` and, for new projects, `"noUncheckedIndexedAccess": true`; add `"exactOptionalPropertyTypes"` where the project can take it, and `"isolatedModules"` for bundler compatibility. Tighten per project; never loosen below the floor.
- **ESM by default** for new projects — `"type": "module"`, `.js` extensions in import paths. CJS only where consumers require it; dual-publish through `exports` for libraries that need both.
- **Branded types for domain identifiers** (`type UserId = string & { readonly __brand: "UserId" }`), so IDs can't be mixed up, at zero runtime cost.
- **Error model.** Throw `Error` subclasses that callers can tell apart with `instanceof`, never strings or plain objects; distinguish recoverable from non-recoverable by class, not message text. `Result<T, E>` is fine in libraries where errors-as-values fit; `AggregateError` for multi-failure cases.
- **Cancellation.** Anything that can take time accepts an optional `signal: AbortSignal` and passes it down.
- **Public API.** Named exports only, re-exported through one `index.ts` per package; `@internal` JSDoc for tooling-only exports; type-level tests (`tsd`, `expect-type`) for libraries that publish types. Prefer a const object with `as const` to `enum`.

### ADR checklist for TypeScript work

Public surface and the type-level tests covering it; async commitments (where cancellation propagates, where work runs in parallel); the error contract (thrown vs returned); build target (Node version, browsers, ESM/CJS, bundler); invariants affected, linked into `.invariants` ([framework](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/invariants-framework.md)).

## Implementation

- **No `any` in committed code.** Use `unknown` and narrow; `catch (err: unknown)`.
- **Validate at the boundary.** Network responses, files and other untyped input are checked at runtime — a schema validator such as `zod` or `io-ts`, or a type guard — before they become typed data. An `as` cast needs a guard behind it. `@ts-ignore` needs a comment and an issue link.
- **Immutable data.** `readonly` properties and `readonly` arrays/tuples for data that doesn't change; `as const` for literals.
- **Tests: Vitest** for new projects; Mocha + Chai where entrenched (Lodestar); Jest where already set up.
- **Lint and format:** ESLint with [`@chainsafe/eslint-config`](https://github.com/ChainSafe/eslint-config), which brings Prettier.

### tsconfig baseline for new packages

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "isolatedModules": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "declaration": true,
    "declarationMap": true,
    "sourceMap": true,
    "outDir": "dist"
  }
}
```

## Verify

Run what the project's CI runs; the usual baseline is:

```
yarn lint
yarn prettier --check '**/*.{ts,json,md}'
yarn tsc --noEmit
yarn build
yarn test --coverage
yarn audit
```

Libraries that publish types also run their type-level tests. If you cannot run these, say so in your summary.

## Related

- Review: `chainsafe-typescript-reviewer`.
- Workflow: `chainsafe-research-plan-implement` for planned work.
- Idioms and gotchas: [`languages/typescript/idioms.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/typescript/idioms.md), [`languages/typescript/gotchas.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/typescript/gotchas.md).
