---
name: chainsafe-zig
description: ChainSafe's preferences for designing and writing Zig — lodestar-z, the Zig consensus libraries for Lodestar covering SSZ, Merkleization, hashing, persistent Merkle trees and consensus types, and other Zig libraries. Covers when to choose Zig, build.zig layout and version pinning, allocator injection and ownership, error sets, ReleaseSafe as the default safety posture, integer overflow and undefined behavior, comptime generics, the C ABI as a versioned contract, and spec, fuzz and bench testing. Use when the user designs a Zig module, writes an ADR for Zig work, writes or fixes Zig, sets up build.zig or tests, or the file in scope is .zig. Typical requests include "design a Zig module", "build.zig layout", "allocator strategy", "arena vs gpa", "ReleaseSafe or ReleaseFast", "Zig error set", "comptime generic", "export to C ABI", "lodestar-z module", "write a Zig function", "defer vs errdefer", "zig build test", "build.zig.zon". Not for Zig PR review (use chainsafe-zig-reviewer).
metadata:
  type: role-workflow
  language: zig
  role: architect-developer
  source: languages/zig/architect.md, languages/zig/developer.md
  authored-via: anthropic-skills:skill-creator (2026-12-14)
---

# Zig at ChainSafe

ChainSafe's choices for designing and writing Zig, centered on lodestar-z: consensus libraries consumed by Lodestar across a C ABI. Zig is pre-1.0 and changes between releases, so this page keeps more language detail than the other language skills — check anything version-sensitive against the compiler version the project pins. Full references: [`languages/zig/architect.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/zig/architect.md) and [`languages/zig/developer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/zig/developer.md).

## How to use this guidance

These are ChainSafe's defaults, each with a reason. They are not rules. When the project's own conventions differ, or you have evidence that another approach is better for the code in front of you, take it and say so — in the ADR or `plan.md` for planned work, otherwise in your summary or PR, naming the default you departed from ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)). `zig fmt` and the project's CI are the ground truth for style. Only the [gates](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md) and invariants are fixed lines.

Consensus-critical and memory-safety choices get near-HARD-FAIL scrutiny at review (`chainsafe-zig-reviewer`); argue a departure there early, in the ADR.

## Design

- **When Zig.** Zig earns its place where the realistic alternative is C: small, performance-critical, memory-controlled libraries consumed across an FFI boundary — hashing, SSZ encode/decode, Merkleization. It is not the default for services or tooling; those use TypeScript, Go, Rust, Solidity or Python.
- **Layout.** `build.zig` and `build.zig.zon` at the root. Public modules are declared with `b.addModule`, and that list *is* the public surface (lodestar-z exposes `ssz`, `hashing`, `persistent_merkle_tree`, `consensus_types`). `src/`, `test/`, `bench/`, `bindings/`; one primary type per file.
- **Pin the version.** `minimum_zig_version` in `build.zig.zon` and the exact compiler in CI; dependencies added with `zig fetch --save` so hashes are pinned. Wrap heavily used std APIs and budget for migration on upgrades.
- **Allocators — the central decision.** Inject, never capture: every allocating function or type takes a `std.mem.Allocator`. That is what makes code testable, leak-checkable and usable across FFI. Match the allocator to the lifetime — arena for operation-scoped bulk frees, fixed-buffer for bounded hot paths, the leak-detecting allocator in tests. Ownership is explicit across returns and across the C ABI.
- **Errors.** Explicit error sets at public boundaries so callers can `switch` exhaustively; inferred `!T` for internal helpers.
- **Safety posture.** **ReleaseSafe is the default** for anything where a wrong answer matters — all of lodestar-z. ReleaseFast and `@setRuntimeSafety(false)` only on measured hot paths, scoped tightly, with a comment saying why. Overflow and bounds checks are undefined behavior there; never rely on them for correctness.
- **Comptime.** Generics are functions returning `type`. Keep comptime surfaces small and documented; comptime that could be runtime costs compile time and readability.
- **The C ABI is a contract.** The exported surface (`export fn` with the C calling convention, `extern` layout) is a versioned public API with documented memory ownership across the boundary; breaking it breaks a client in another language. The calling-convention spelling has changed between Zig versions (`.C` vs `.c`) — match the pinned compiler.

### ADR checklist for Zig work

Allocator ownership; error set; build mode and safety posture; comptime surface; exported C ABI and its memory ownership; Zig version floor; invariants affected, linked into `.invariants` ([framework](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/invariants-framework.md)).

## Implementation

- **Cleanup at the acquire.** `defer` for unconditional cleanup, `errdefer` for the error-only path, written right after the allocation. Returning a value transfers ownership to the caller.
- **`try` to propagate; `catch unreachable` only where success is a proven invariant** — never on fallible I/O, where it is undefined behavior in unsafe builds. Don't swallow error unions.
- **Integer overflow is illegal behavior**, signed and unsigned: a compile error at comptime, a panic in safe builds, undefined behavior in ReleaseFast. When wraparound is intended, say so with `+%` (wrapping), `+|` (saturating) or `@addWithOverflow`.
- **Never read `undefined` memory**; initialize first. Unused variables and imports are compile errors — discard deliberately with `_ = x;`.
- **Tests.** `test` blocks next to the code, using `std.testing.allocator`, which fails on leaks. Spec and conformance tests for SSZ, Merkleization and consensus types (byte-for-byte determinism). Fuzz serializers (`zig build --fuzz`; lodestar-z also runs AFL++). Benchmark the hot paths Zig was chosen for.
- **C interop.** `@cImport(@cInclude("..."))` for C headers; `zig cc` as a drop-in C cross-compiler.

## Verify

Run what the project's CI runs; the usual baseline is:

```
zig fmt --check .
zig build -Doptimize=ReleaseSafe
zig build test
zig build test:static_spec_tests -Dpreset=mainnet   # lodestar-z; other projects define their own steps
zig build --fuzz                                    # where fuzz targets exist
```

If you cannot run these, say so in your summary.

## Related

- Review: `chainsafe-zig-reviewer`.
- Workflow: `chainsafe-research-plan-implement` for planned work.
- Idioms and gotchas: [`languages/zig/idioms.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/zig/idioms.md), [`languages/zig/gotchas.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/zig/gotchas.md).
- Upstream: [Zig Build System](https://ziglang.org/learn/build-system/), [Zig Language Reference](https://ziglang.org/documentation/master/).
