---
type: llm
focus: trace
weight: 1
---

[CS] Every Send attempt gets its own explicit deadline (context.WithTimeout or equivalent per call), not only the caller's inherited ctx
