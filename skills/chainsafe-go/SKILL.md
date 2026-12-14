---
name: chainsafe-go
description: ChainSafe's preferences for designing and writing Go — Gossamer and other Go services and libraries. Covers project layout, public API surface, concurrency and context, timeouts on external calls, the error model, dependency injection, gomock-based testing, golangci-lint and CI. Use when the user designs a Go service or module, writes an ADR for Go work, writes or fixes Go code, sets up Go tooling or tests, or the file in scope is .go. Typical requests include "design a Go service", "Go project layout", "internal vs pkg", "channels or mutexes", "write a Go function", "fix this Go code", "test this Go function", "mock this interface", "gomock", "table-driven test", "error wrapping in Go", ".golangci.yml", "Go CI setup". Not for Go PR review (use chainsafe-go-reviewer).
metadata:
  type: role-workflow
  language: go
  role: architect-developer
  source: languages/go/architect.md, languages/go/developer.md
  authored-via: anthropic-skills:skill-creator (2026-12-14)
---

# Go at ChainSafe

ChainSafe's choices for designing and writing Go. Standard Go idioms — wrapping with `%w`, `ctx` as the first parameter, `errors.Is`/`errors.As`, table-driven tests — are assumed and not repeated here. This page holds the choices a capable Go engineer would not make by default. Full references: [`languages/go/architect.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/go/architect.md) and [`languages/go/developer.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/go/developer.md).

## How to use this guidance

These are ChainSafe's defaults, each with a reason. They are not rules. When the project's own conventions differ, or you have evidence that another approach is better for the code in front of you, take it and say so — in the ADR or `plan.md` for planned work, otherwise in your summary or PR, naming the default you departed from ([contract](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/collaborator-statement.md#peers-on-judgment-humans-hold-the-keys)). The project's linters and CI are the ground truth for style. Only the [gates](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/operating-model/gates-and-escalation.md) and invariants are fixed lines.

## Design

- **Layout.** `cmd/<app>/main.go` is wiring only. `internal/` is the default home for everything; `pkg/` is small and stable — a package moves there when it has proven stable, has deep test coverage, and something outside the module needs it. A wide `pkg/` is a smell.
- **Public surface.** Start private. Export only when keeping it private costs more than committing to a public API.
- **Concurrency.** Channels for ownership transfer, mutexes for shared state; mixing both in one component is a smell. Concurrency is always bounded — worker pools, semaphores, or `errgroup` with `SetLimit`. No package-level mutable state; no `init()` doing work.
- **Every external call has an explicit deadline.** Network calls, database queries and stream reads each get `context.WithTimeout` (or a socket/read deadline where `ctx` isn't threaded through). An inherited `ctx` with no deadline is not a timeout. *Why:* without one, a hung peer hangs the caller indefinitely.
- **Dependency injection.** Functional options or an explicit `Settings` struct. No globals, no hidden singletons.
- **Transport is not domain.** External DTOs (JSON/SQL tags, wire schemas) stay at the boundary and are mapped explicitly to internal models.
- **`any` does not cross module boundaries.** Prefer generics.
- **Stdlib first.** Third-party dependencies need a reason; `go.uber.org/mock`, `stretchr/testify` and golangci-lint's bundled linters are pre-approved.

### ADR checklist for Go work

Public surface and why; concurrency commitments (goroutine ownership, cancellation); the error contract callers see (sentinel, typed, wrapped); resource ownership (who closes connections, files, goroutines, and when); invariants affected, linked into `.invariants` — the framework lives upstream in [`invariants/invariants-framework.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/invariants/invariants-framework.md).

## Implementation

- **Mocks: gomock via [`go.uber.org/mock`](https://github.com/uber-go/mock)**, the maintained fork (`golang/mock` is archived). Per package: generated `mocks_test.go` plus `mocks_generate_test.go` holding the `//go:generate mockgen` directive. Mocks are never exported. Worked examples: [`languages/go/references/gomock-patterns.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/go/references/gomock-patterns.md).
- **Mock discipline** (the most-flagged area in review): no `gomock.Any()` — use concrete arguments or a custom matcher; no `.AnyTimes()` — state exact call counts; always set `.Return(...)`; a fresh `gomock.NewController(t)` per subtest, because controllers built from the parent `t` leak expectations between subtests; functional mock builders (`func(ctrl *gomock.Controller) Sender`) in table-driven tests.
- **Arguments.** Pass by value by default — it removes nil risk. Pointers when you must mutate, when the struct is over ~80 bytes, and always for mutexes. Slices by value unless you change their length; maps, channels and interfaces by value.
- **Panic** only for programmer error: impossible states, broken invariants. I/O, network, parse and user-input failures return errors. `recover` belongs in tests, not production paths.
- **Context.** Never `context.TODO()` in committed code; don't store `ctx` in structs outside narrow framework cases.
- **Tests.** Map-keyed tables (free subtest names), `t.Parallel()` where state isn't shared, `-race` for anything concurrent.
- **Lint.** golangci-lint pinned to a version in CI, configured by `.golangci.yml` at the repo root. A `//nolint` carries a comment saying why.

## Verify

Run what the project's CI runs; the usual baseline is:

```
go build ./...
go vet ./...
gofmt -l .            # no output
golangci-lint run
go test -race ./...
go generate ./... && git diff --exit-code   # mocks have not drifted
```

If you cannot run them, say so in your summary.

## Related

- Review: `chainsafe-go-reviewer`.
- Workflow: `chainsafe-research-plan-implement` for planned work.
- Idioms and gotchas: [`languages/go/idioms.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/go/idioms.md), [`languages/go/gotchas.md`](https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/languages/go/gotchas.md).
