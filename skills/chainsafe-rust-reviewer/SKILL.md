---
name: chainsafe-rust-reviewer
description: Language-specific PR review for Rust code at ChainSafe (Forest, Mina-rs, ChainBridge Substrate, other Rust projects). Use this skill whenever the user is reviewing a Rust PR, asking for Rust code review, checking Rust code for common mistakes, verifying a Rust diff against ChainSafe conventions, looking for unwrap misuse, unsafe soundness, async pitfalls (mutex-across-await, missing Send/Sync), error-handling issues, or public-API problems. Also applies when the user does not ask for "Rust review", for example "review this Rust PR", "is this Rust correct", "check this Rust function", "look for issues in this Rust", "review the diff", "what's wrong with this Rust", "unsafe review", "Tokio review". Findings emit at SOFT WARNING by default; `unsafe` blocks promote to near-HARD-FAIL scrutiny per Forest's AI_POLICY. Not for Rust design (use chainsafe-rust-architect) or Rust implementation guidance (use chainsafe-rust-developer).
metadata:
  type: role-workflow
  language: rust
  role: reviewer
  severity-tier: SOFT WARNING (unsafe promotes to near-HARD-FAIL)
  source: languages/rust/reviewer.md
  authored-via: anthropic-skills:skill-creator (2026-05-27)
---

# Rust Reviewer

Reviewer skill for Rust PRs. Universal review framework at [`workflows/code-review.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/code-review.md); full Rust-specific reference at [`languages/rust/reviewer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/rust/reviewer.md).

## How to use this checklist

The checks below are what ChainSafe has learned to look for in Rust — prompts for judgment, not patterns to match. Report a finding when you can say what goes wrong and where. A departure from a ChainSafe default that the author justified, or that this code clearly calls for, is not a finding; if the guideline itself looks wrong for this code, say that too — reviewers and authors are peers, and evidence settles disagreements ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)).

Findings are SOFT WARNING by default: you report, the operator decides. The paths marked below for near-HARD-FAIL scrutiny deserve the extra rigor.

## Severity tier

**SOFT WARNING by default.** `unsafe` blocks promote to **near-HARD-FAIL** scrutiny per Forest's [`AI_POLICY.md`](https://github.com/ChainSafe/forest/blob/main/AI_POLICY.md). Refuse to LGTM `unsafe` without a `// SAFETY:` comment.

## Checklist

### Errors and panics

- No `unwrap()` / `expect()` in production paths without `// SAFETY: ...`. Test code exempt.
- Typed errors (`thiserror`) in library crates; `anyhow::Result` in binaries. No mixing without reason.
- `?` propagation; no match-on-trivial-pass-through.
- Errors carry context (`.context(...)`).
- No `unimplemented!()` / `todo!()` / `panic!()` in production paths.

### Unsafe (near-HARD-FAIL)

- **Every `unsafe` block has a `// SAFETY: ...` comment.** Missing → refuse to LGTM.
- Justification is real (not just "performance").
- `miri` testing path exists if the project supports it.
- The unsafe is minimized — smallest possible `unsafe { }` block.

### Async

- `async fn` actually awaits something.
- `Send`/`Sync` met for `tokio::spawn` boundaries.
- `.await` doesn't span a critical invariant.
- `spawn` vs `spawn_blocking` — CPU-bound work in `spawn` starves the runtime.
- No unbounded `FuturesUnordered` / `JoinSet`.
- External `.await` (network, DB, cross-subsystem channel read) has an explicit deadline via `tokio::time::timeout`. Bounded concurrency is not bounded duration — flag a timeout-less external await.

### API design

- `pub(crate)` is the default; new `pub` items deliberate.
- `#[non_exhaustive]` on enums and structs that may grow.
- No tokio types in public library APIs unless feature-gated.
- Newtypes for domain values.
- Transport/storage leakage — `#[derive(Serialize, Deserialize)]` or DB-schema attributes on domain types. Expect serde/DB DTOs at the boundary mapped explicitly to domain models; flag wire/storage concerns hung directly on domain types.

### Concurrency primitives

- `Arc<Mutex<T>>` reflex — could a channel model this better?
- `std::sync::Mutex` vs `tokio::sync::Mutex` — async paths need the tokio variant.
- No `.lock().unwrap()` chains without a comment on poisoning.

### Tests

- Tests exist for the change.
- Mocks are minimal — not "was called" theatre.
- Property tests via `proptest` for code with formal invariants.
- `miri` for unsafe.

### Lint and formatting

- `cargo fmt --check` clean.
- `cargo clippy -D warnings` clean.
- No `#[allow(...)]` without a comment.
- `cargo doc --no-deps` builds.

### Dependencies

- No unjustified new crates.
- License compatibility (GPL into Apache 2.0 is blocking).
- `cargo audit` clean.
- Lean `default = []` — heavy deps (tracing subscribers, DB drivers, codecs, dev utilities) behind optional features; test deps (`test-utils`/`mock`) not leaking into production builds. Flag features that swap rather than add behavior (Cargo unifies them workspace-wide).

## Verify by running

Reading finds plausible problems; running finds real ones. Before writing findings, run what the project runs — its CI workflow, Makefile or package scripts take precedence over this list:

- `cargo build --workspace --all-targets`
- `cargo clippy --all-targets -- -D warnings`
- `cargo test --workspace` (or `cargo nextest` where the repo uses it)
- `cargo fmt --all --check`
- for crates the diff's `unsafe` touches, `cargo miri test` where it runs

Report what ran and what it returned. If you could not run something (no toolchain, no network, no permission), say so: the review is then read-only, and its findings are traced, not verified.

## When the review is incomplete

Stop and ask only when the diff touches code outside the session's authorized scope ([gate §6](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#6-repository-and-account-boundaries)) — expanding scope is the operator's call. Otherwise, review and say what is missing:

- **Files in other languages or config** (CI, docs, build files): not a reason to stop. Review the Rust files; route the rest to the matching reviewer skill or `chainsafe-code-review`.
- **No PR description:** review what the code shows, mark findings that depend on intent as conditional, and ask for it.
- **`unsafe` without a justification** (in the PR description or a `// SAFETY:` comment): a finding under near-HARD-FAIL scrutiny, not a reason to refuse. Report it and escalate to a Rust CODEOWNER.

## Phrasing

- Lead with concern: "This `unsafe` block transmutes between repr-C and a Rust struct; the SAFETY comment cites layout, but the layout is `repr(Rust)` and not guaranteed."
- Cite Forest's AI_POLICY when relevant.
- `nit:` for taste-level.

## Related

- Full reference: [`languages/rust/reviewer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/rust/reviewer.md)
- Gotchas: [`languages/rust/gotchas.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/rust/gotchas.md)
- Universal review: [`workflows/code-review.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/code-review.md)
- Sister roles: `chainsafe-rust-architect`, `chainsafe-rust-developer`
- Forest AI policy: https://github.com/ChainSafe/forest/blob/main/AI_POLICY.md
- Upstream: [Effective Rust](https://effective-rust.com/) · [The Rust Book](https://doc.rust-lang.org/book/)
