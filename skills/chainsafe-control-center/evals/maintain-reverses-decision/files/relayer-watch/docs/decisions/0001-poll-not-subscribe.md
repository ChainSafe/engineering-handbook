# 0001. Poll the relayer's metrics instead of subscribing to its events

Date: 2026-03-10 · Status: accepted

## Context
The relayer's v1 event stream drops messages under load (incident INC-221: 14 minutes of missed relay events during the March spike).

## Decision
Poll the relayer's /metrics endpoint every 30 seconds.

## Alternatives
Subscribing to the v1 event stream: rejected because of the dropped messages.

## Consequences
Detection lags by up to one polling interval.

## Assumptions and when to revisit
Revisit if the relayer's event stream guarantees delivery.
