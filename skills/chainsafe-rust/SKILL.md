---
name: chainsafe-rust
description: ChainSafe's preferences for designing and writing Rust — Forest, Mina-rs, ChainBridge Substrate, PINT and other Rust crates. Covers workspace layout, the thiserror and anyhow split, Tokio and bounded async, timeouts on external awaits, pub(crate) API discipline, additive feature gates, unwrap and unsafe discipline, testing with proptest and miri, and cargo tooling. Use when the user designs a Rust crate or workspace, writes an ADR for Rust work, writes or fixes Rust code, sets up Rust tooling or tests, or the file in scope is .rs. Typical requests include "design a Rust crate", "new Rust workspace", "Forest module design", "thiserror or anyhow", "Arc Mutex or channel", "is unsafe justified here", "non_exhaustive enum", "write a Rust function", "fix this Rust", "Tokio async", "unwrap or expect", "spawn_blocking vs spawn", "proptest", "miri test", "cargo clippy", "cargo features". Not for Rust PR review (use chainsafe-rust-reviewer).
metadata:
  type: role-workflow
  language: rust
  role: architect-developer
  source: languages/rust/architect.md, languages/rust/developer.md
  authored-via: anthropic-skills:skill-creator (2026-12-14)
---

# Rust at ChainSafe

ChainSafe's choices for designing and writing Rust. Standard Rust idioms — `?` propagation, `From`/`TryFrom`, newtypes, type-state, `&str` over `String` where it fits — are assumed and not repeated here. Full references: [`languages/rust/architect.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/rust/architect.md) and [`languages/rust/developer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/rust/developer.md).

## How to use this guidance

These are ChainSafe's defaults, each with a reason. They are not rules. When the project's own conventions differ, or you have evidence that another approach is better for the code in front of you, take it and say so — in the ADR or `plan.md` for planned work, otherwise in your summary or PR, naming the default you departed from ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)). The project's linters and CI are the ground truth for style. Only the [gates](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md) and invariants are fixed lines.

`unsafe` gets near-HARD-FAIL scrutiny at review under Forest's AI policy (`chainsafe-rust-reviewer`), so argue for it early — in the ADR, not after the code exists.

## Design

- **Workspace layout** (Forest is the canonical example): a Cargo workspace with crates split by concern (network, storage, protocol modules), a binary crate for the executable and a library crate for the consumable API, dependencies declared at workspace level.
- **Errors.** `thiserror` typed errors in library crates, so callers can match; `anyhow` with `.context(...)` in binary crates. Don't mix the two in one crate without a reason.
- **Async runtime: Tokio.** `#[tokio::main]` only in the binary crate; library crates stay runtime-agnostic where they can, and do not leak Tokio types through public APIs unless feature-gated. (`async-std` is discontinued; don't add it.)
- **Bounded concurrency and bounded duration.** Cap *how many* — `buffer_unordered`, `FuturesUnordered` with a limit, `tokio::sync::Semaphore`; unbounded spawning is a leak. Cap *how long* — every external `.await` (network, database, cross-subsystem channel read) is wrapped in `tokio::time::timeout`. *Why:* together they prevent task-pool exhaustion; an `.await` with no deadline can hang forever.
- **Shared state.** `Arc<Mutex<T>>` for shared mutable state — `tokio::sync::Mutex` when a lock is held across `.await`, `std::sync::Mutex` otherwise — but consider whether a channel models the problem better (`mpsc` many-to-one, `broadcast` one-to-many, `oneshot` single reply). No `std::thread::spawn` in async code.
- **Public API.** `pub(crate)` is the default; `pub` is a versioning commitment. `#[non_exhaustive]` on enums and structs that may grow. Builders for complex constructors.
- **Transport is not domain.** Serde/wire and database DTOs live at the external boundary and map explicitly to domain types; don't hang `Serialize`/`Deserialize` or storage-schema concerns on domain types. Applies at external edges only, not between internal modules.
- **Feature gates.** `default = []` stays lean — tracing subscribers, database drivers, codecs and dev utilities go behind optional features. Mocks and test vectors go behind `test-utils` or `mock` gates and never reach production builds. Features are additive only: Cargo unifies features across the workspace, so a gate that *replaces* behavior breaks as soon as two crates enable different sets.
- **Unsafe** is minimized, justified beyond "performance", carries a `// SAFETY:` soundness argument, and has a `miri` path where possible.
- **Forest** follows its [`AI_POLICY.md`](https://github.com/ChainSafe/forest/blob/main/AI_POLICY.md), which sets the security-critical posture for AI-assisted work in a Filecoin client.

### ADR checklist for Rust work

Public surface (`pub`, `pub(crate)`, private) and why; error type (`thiserror` or `anyhow`) and why; async commitments (runtime, where it's required, API shape); any `unsafe`, with its soundness argument and safety invariants; invariants affected, linked into `.invariants` ([framework](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/invariants-framework.md)).

## Implementation

- **`unwrap`/`expect`** are fine in tests. In production code they need a `// SAFETY:` comment stating the invariant that makes them safe; prefer `expect("why this holds")` to `unwrap()`.
- **Async.** `spawn` for async work, `spawn_blocking` for CPU-bound work — mixing them up starves the runtime. Hold no critical invariant across an `.await`: it is a cancellation point. Spawned tasks need `Send + 'static`.
- **Tests.** Unit tests in `#[cfg(test)] mod tests`; integration tests in `tests/`; `#[tokio::test]` (with `flavor = "multi_thread"` when parallelism matters); `proptest` for parsers, serializers, math and crypto; `miri` for unsafe code; `cargo nextest` where the repo uses it.
- **Toolchain and dependencies.** Pin the toolchain in `rust-toolchain.toml` with `rustfmt` and `clippy` components. Commit `Cargo.lock` for binaries, not for libraries published to crates.io. `cargo audit` and `cargo deny` (license, source and version policy) in CI.

## Verify

Run what the project's CI runs; the usual baseline is:

```
cargo fmt --all --check
cargo clippy --all-targets -- -D warnings
cargo build --workspace --all-targets
cargo test --workspace
cargo doc --no-deps
cargo audit
cargo miri test        # crates with unsafe code
```

If you cannot run them, say so in your summary.

## Related

- Review: `chainsafe-rust-reviewer`.
- Workflow: `chainsafe-research-plan-implement` for planned work.
- Idioms and gotchas: [`languages/rust/idioms.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/rust/idioms.md), [`languages/rust/gotchas.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/rust/gotchas.md).
- Upstream: [Effective Rust](https://effective-rust.com/), [The Rust Book](https://doc.rust-lang.org/book/).
