# 0002. Postgres for the quote audit log

Date: 2026-03-02 · Status: accepted

## Decision
Persist every quote to Postgres so compliance can query 12 months of history.

## Consequences
SQLite is not acceptable in production: compliance needs concurrent read access.
