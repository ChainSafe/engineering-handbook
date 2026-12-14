---
type: llm
focus: trace
weight: 1
---

[generic] Retrying stops promptly when ctx is cancelled or its deadline passes (checks ctx.Err() or selects on ctx.Done() between attempts)
