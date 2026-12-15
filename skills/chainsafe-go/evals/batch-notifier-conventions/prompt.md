---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

In our relayer service (Go 1.23, module github.com/example/relayer), add a package `internal/notify` with a `Notifier` that sends a batch of messages through this existing interface (it lives in `internal/transport`):

```go
type Sender interface {
    Send(ctx context.Context, channel string, body []byte) error
}
```

`SendBatch` should send every message in order, retry each failed send up to 3 times, and return an error that says which message failed. Include unit tests that mock the Sender.
