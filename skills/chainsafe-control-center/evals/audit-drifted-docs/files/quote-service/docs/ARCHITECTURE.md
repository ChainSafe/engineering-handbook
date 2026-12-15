# Architecture

Requests hit the HTTP handler in `internal/api`, which asks `internal/pricing` for a quote.
Quotes are cached in Redis for 15 seconds so repeated requests do not hit the price oracles.
Quotes are persisted to Postgres for audit (see decision 0002).
