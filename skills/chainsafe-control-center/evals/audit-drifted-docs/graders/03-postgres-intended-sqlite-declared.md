---
type: llm
focus: trace
weight: 1
---

Reports that decision 0002 and ARCHITECTURE.md say Postgres while config/production.yaml declares SQLite, and treats it as a gap between intended and declared state for the operator to resolve (decision 0002 says SQLite is not acceptable in production), not just as a doc typo to edit
