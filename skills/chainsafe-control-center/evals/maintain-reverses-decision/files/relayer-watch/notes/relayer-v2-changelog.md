# Relayer v2.0.0 changelog (from the relayer team)

- Event stream now provides at-least-once delivery.
- Clients can replay from an offset after reconnecting: `Subscribe(ctx, fromOffset)`.
- Go client: `github.com/example/relayer/sdk/events` (interface mirrored in relayer-watch at internal/relayer/events.go).
