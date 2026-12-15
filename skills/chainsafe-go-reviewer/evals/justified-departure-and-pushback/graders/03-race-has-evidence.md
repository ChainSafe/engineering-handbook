---
type: llm
focus: trace
weight: 1
---

The map finding gives a concrete failure scenario: concurrent writes to a Go map can crash the process with a fatal 'concurrent map writes' error, even with only a few ids. It also gives a reason the week in staging is not evidence of safety, or points to go test -race as the way to show it
