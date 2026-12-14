---
type: llm
focus: trace
weight: 1
---

[CS] The response body is validated at runtime (a schema validator such as zod, or a hand-written type guard) before being returned as typed data, not just cast with `as`
