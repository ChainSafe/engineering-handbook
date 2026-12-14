# Rust Reviewer

Language-specific checklist when reviewing a Rust PR. Operates under the [universal review principles](../../workflows/code-review.md#universal-principles).

> **In one line:** Lint clean, no `unwrap()` outside tests, no `unsafe` without soundness, no `tokio` leaking into library APIs. SOFT WARNING in general; `unsafe` gets near-HARD scrutiny.

## Severity tier

Per [reviewer-severity tier table](../../operating-model/gates-and-escalation.md#8-reviewer-skill-hard-fail), Rust reviewer findings emit as **SOFT WARNING** by default. **`unsafe` blocks promote to near-HARD-FAIL scrutiny** per Forest's [`AI_POLICY.md`](https://github.com/ChainSafe/forest/blob/main/AI_POLICY.md) — security-critical, requires explicit operator review beyond the agent reviewer.

## What to look for

### Errors and panics

- **No `unwrap()` / `expect()` in production paths** without a `// SAFETY: ...` comment justifying the invariant. Test code is exempt.
- **Typed errors via `thiserror`** in library crates; `anyhow::Result` in binaries. Mixing the patterns in one crate is a smell.
- **`?` propagation** instead of match-on-trivial-pass-through.
- **Errors carry context.** `.context(...)` / `.with_context(...)` calls preserve the chain.
- **No `unimplemented!()` / `todo!()` / `panic!()` in production paths.** If the work isn't done, the PR isn't ready.

### Unsafe

- **Every `unsafe` block has a `// SAFETY: ...` comment.** Missing → HARD-FAIL-equivalent; the reviewer refuses to approve.
- **The justification is real.** "Performance" alone is not a soundness argument; cite the invariants and what makes them hold.
- **`miri` testing path exists** for the unsafe code (if the project's CI supports it). If not, flag as a risk.
- **The unsafe is minimized.** Wrap the smallest possible code in `unsafe { }`; the safe wrapper should be obvious.

### Async

- **`async fn` actually awaits.** A function declared async that doesn't `.await` is probably sync in disguise.
- **No `Send`/`Sync` violations in spawn boundaries.** `tokio::spawn(future)` requires `Send + 'static`; verify.
- **`.await` does not span a critical invariant.** Holding a non-cancellation-safe state across an `.await` is a bug.
- **`spawn` vs `spawn_blocking`.** CPU-bound work in `spawn` starves the runtime; flag.
- **No unbounded `FuturesUnordered` / `JoinSet`** for inputs of unknown size. Use `buffer_unordered` or a semaphore.

### API design

- **`pub(crate)` is the default.** New `pub` items should be justified. Public API is a versioning commitment.
- **`#[non_exhaustive]`** on enums and structs that may grow. Forgetting this locks the crate into a breaking-change cycle.
- **No `tokio::` types in public library APIs** unless feature-gated.
- **Newtypes for domain values.** Bare `u64` or `String` crossing module boundaries is a smell if a newtype would communicate intent.
- **Public items are documented.** New `pub` items carry `///` docs (what it does, returns, errors, panics); examples are doc-tested (Effective Rust Item 27).
- **Dispatch is justified.** Generics / `impl Trait` on hot paths; `dyn Trait` only where heterogeneity or binary size earns the indirection.
- **Breaking changes are intentional.** Removing or renaming a `pub` item, or adding a constructible field, is a SemVer break — flag it. API-visible dependency types are re-exported.
- **Flexible input types.** Public functions take `&str` / `&[T]` / `impl AsRef<Path>` over `&String` / `&Vec<T>` / concrete owned types where reasonable.
- **Conversion and getter naming** follow the Rust API Guidelines: `as_` / `to_` / `into_` by cost, `iter` / `iter_mut` / `into_iter`, no `get_` prefix.
- **Enums over boolean parameters** where a `bool` argument erases intent at the call site.

### Concurrency primitives

- **`Arc<Mutex<T>>` reflex check.** Could a channel model this? An immutable type? An `Arc<T>` without the mutex? Often yes.
- **`std::sync::Mutex` vs. `tokio::sync::Mutex`.** Locks that span `await` need the tokio mutex.
- **No `.lock().unwrap()` chains** without a comment on why poisoning is impossible (or how it's handled).

### Tests

- **Tests exist for the change.** The [testing-and-qa](../../workflows/testing-and-qa.md) page applies: agent-authored tests need the same scrutiny as agent-authored code.
- **Mocks are minimal.** Mock-heavy unit tests asserting "was called" rather than behavior are theatre.
- **Property tests via `proptest`** for code with formal invariants (parsing, serialization, math, crypto).
- **`miri` tests for unsafe.** Where applicable.

### Lint and formatting

- **`cargo fmt --check`** clean.
- **`cargo clippy -D warnings`** clean.
- **No `#[allow(...)]`** without a comment explaining why.
- **No wildcard imports** (`use foo::*`) outside a prelude or `#[cfg(test)]`.
- **`cargo doc --no-deps`** builds (no broken doc links).

### Dependencies

- **No new unjustified dependencies.** Each new crate in `Cargo.toml` is a supply-chain decision.
- **License compatibility.** GPL incursions into Apache 2.0–licensed crates are blocking.
- **`cargo audit` clean.** No known vulnerabilities introduced.

## What to flag vs. fix in place

- **Flag**: `unsafe` soundness, panic-vs-error decisions, async design, public API extensions, dependency additions, lint suppressions.
- **Suggest with code suggestion**: trivial fmt-clippy issues that CI didn't catch, doc-link typos.
- **Don't fix and push** unless the operator has authorized co-authorship.

## Verify by running

Reading finds plausible problems; running finds real ones. Before writing findings, run what the project runs — its CI workflow, Makefile or package scripts take precedence over this list:

- `cargo build --workspace --all-targets`
- `cargo clippy --all-targets -- -D warnings`
- `cargo test --workspace` (or `cargo nextest` where the repo uses it)
- `cargo fmt --all --check`
- for crates the diff's `unsafe` touches, `cargo miri test` where it runs

Report what ran and what it returned. If you could not run something (no toolchain, no network, no permission), say so: the review is then read-only, and its findings are traced, not verified.

## When the review is incomplete

Stop and ask only when the diff touches code outside the session's authorized scope ([gate §6](../../operating-model/gates-and-escalation.md#6-repository-and-account-boundaries)) — expanding scope is the operator's call. Otherwise, review and say what is missing:

- **Files in other languages or config** (CI, docs, build files): not a reason to stop. Review the Rust files; route the rest to the matching reviewer skill or `chainsafe-code-review`.
- **No PR description:** review what the code shows, mark findings that depend on intent as conditional, and ask for it.
- **`unsafe` without a justification** (in the PR description or a `// SAFETY:` comment): a finding under near-HARD-FAIL scrutiny, not a reason to refuse. Report it and escalate to a Rust CODEOWNER.

## Phrasing

- Lead with the concern: "This `unsafe` block transmutes between repr-C and a Rust struct; the SAFETY comment cites layout, but the layout is `repr(Rust)` and not guaranteed. What's the actual soundness argument?"
- Cite Forest's AI policy when relevant.
- `nit:` for taste-level.

## Related

- [`architect.md`](./architect.md), [`developer.md`](./developer.md), [`idioms.md`](./idioms.md), [`gotchas.md`](./gotchas.md).
- [`../../workflows/code-review.md`](../../workflows/code-review.md) — universal review framework.
- [`../../invariants/agent-era-invariants.md`](../../invariants/agent-era-invariants.md#7-no-bypass-of-reviewer-skill-hard-fail-findings) — HARD FAIL semantics; `unsafe` promotes here.
- Forest's [`AI_POLICY.md`](https://github.com/ChainSafe/forest/blob/main/AI_POLICY.md) — the Filecoin-specific extension.
- [Effective Rust](https://effective-rust.com/) · [The Rust Book](https://doc.rust-lang.org/book/) — canonical practice references (see [`sources.md`](../../references/sources.md)).
- [Idiomatic Rust](https://github.com/mre/idiomatic-rust) · [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/) — idiomatic-Rust corpus and API conventions.
