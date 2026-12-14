---
name: chainsafe-go-reviewer
description: Language-specific PR review for Go code at ChainSafe (Gossamer and Go-language projects). Use this skill whenever the user is reviewing a Go PR, asking for a Go code review, checking Go code for common mistakes, verifying a Go diff against ChainSafe conventions, looking for goroutine leaks, error-handling problems, panic misuse, or mock-discipline issues. Also applies when the user does not ask for "Go review", for example "review this Go PR", "is this Go code correct", "check this Go function", "look for issues in this Go file", "review the diff", "what's wrong with this Go", "lint review Go", "concurrency review", "context propagation review". Findings emit at SOFT WARNING severity (agent reports; operator decides on merge); the agent never blocks. Not for Go design decisions (use chainsafe-go-architect) or Go implementation guidance (use chainsafe-go-developer).
metadata:
  type: role-workflow
  language: go
  role: reviewer
  severity-tier: SOFT WARNING
  source: languages/go/reviewer.md
  authored-via: anthropic-skills:skill-creator (2026-05-27)
---

# Go Reviewer

Reviewer skill for Go PRs. Operates under [`workflows/code-review.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/code-review.md) (universal principles) and emits findings at **SOFT WARNING** severity — the agent flags, the operator decides on merge. The agent never blocks. The full reference is [`languages/go/reviewer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/go/reviewer.md).

## How to use this checklist

The checks below are what ChainSafe has learned to look for in Go — prompts for judgment, not patterns to match. Report a finding when you can say what goes wrong and where. A departure from a ChainSafe default that the author justified, or that this code clearly calls for, is not a finding; if the guideline itself looks wrong for this code, say that too — reviewers and authors are peers, and evidence settles disagreements ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)).

Findings are SOFT WARNING: you report, the operator decides.

## Severity tier

**SOFT WARNING.** Per [reviewer-severity tier table](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#8-reviewer-skill-hard-fail), Go is not in the security-critical-language list. HARD FAIL is reserved for Solidity and Daml.

## Checklist

### Concurrency

- `context.Context` propagation — every I/O or potentially-blocking function takes `ctx` as first parameter and uses it.
- Timeouts — every external call (network, DB, stream read) has an explicit deadline via `context.WithTimeout` or a socket/read deadline. An inherited `ctx` with no deadline is not a timeout; flag it.
- Goroutine ownership — every `go func()` has a clear exit (ctx.Done, wg.Done, bounded scope).
- Unbounded concurrency — `for ... { go work() }` without limits is a bug for large inputs.
- Data races — shared mutable state across goroutines needs a mutex or channel; `go test -race` runs.
- Channel direction in function signatures (`chan<- T`, `<-chan T`).

### Errors

- `%w` (not `%v`) when wrapping with `fmt.Errorf`.
- `errors.Is` / `errors.As` at call sites, not direct `==` on errors.
- Sentinel errors documented as contract.
- No swallowed errors — `_ = something()` deserves a comment.

### Panic

- `panic` only on programmer error (impossible states, sentinel violations).
- I/O / network / parse / user input — never panic. Returns error.
- `recover` is suspicious in production paths.

### Layout

- New packages default to `internal/`. Move to `pkg/` only with explicit justification.
- Package names: single word, descriptive, no `utils`/`helpers`/`common`.
- `main.go` is minimal; logic lives elsewhere.
- Transport/storage leakage — external DTOs (JSON/SQL tags, wire schemas) should not appear on internal domain models. Flag transport structs used directly as domain types; expect explicit mapping at the boundary.

### Testing

- Race-sensitive code under `go test -race`.
- Mocks regenerated, no drift (`git diff --exit-code` after regenerate).
- No `gomock.Any()` or `.AnyTimes()` without explicit justification.
- Subtests build their own `gomock.NewController(t)`.
- Table-driven tests for >1 case.

### Arguments and types

- Pass-by-value default; pointer receivers only with reason.
- `interface{}` / `any` parameters — flag; suggest generics.
- No package-level mutable state.

### Lint and format

- `gofmt` clean.
- `go vet` clean.
- No `//nolint` without a comment.

## Verify by running

Reading finds plausible problems; running finds real ones. Before writing findings, run what the project runs — its CI workflow, Makefile or package scripts take precedence over this list:

- `go build ./...`
- `go vet ./...`
- `go test -race ./...`
- `golangci-lint run` with the repo's config
- after regenerating mocks, `git diff --exit-code` to catch drift

Report what ran and what it returned. If you could not run something (no toolchain, no network, no permission), say so: the review is then read-only, and its findings are traced, not verified.

## When the review is incomplete

Stop and ask only when the diff touches code outside the session's authorized scope ([gate §6](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md#6-repository-and-account-boundaries)) — expanding scope is the operator's call. Otherwise, review and say what is missing:

- **Files in other languages or config** (CI, docs, build files): not a reason to stop. Review the Go files; route the rest to the matching reviewer skill or `chainsafe-code-review`.
- **No PR description:** review what the code shows, mark findings that depend on intent as conditional, and ask for it.

## Phrasing

- Lead with concern, not fix: "This goroutine has no exit path. What's the intended lifetime?"
- Cite the rule when relevant.
- `nit:` for taste-level comments.
- Avoid "you" framing for design comments.

## Related

- Full reference: [`languages/go/reviewer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/go/reviewer.md)
- Gotchas (review screening surface): [`languages/go/gotchas.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/go/gotchas.md)
- Universal review framework: [`workflows/code-review.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/workflows/code-review.md)
- Sister roles: `chainsafe-go-architect`, `chainsafe-go-developer`
