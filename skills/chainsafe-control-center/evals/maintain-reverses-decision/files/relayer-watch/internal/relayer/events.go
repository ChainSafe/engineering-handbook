package relayer

import "context"

// Event is one relay event from the relayer's v2 event stream.
type Event struct {
	Offset    uint64
	RelayedAt int64 // unix seconds
}

// EventStream mirrors the relayer v2 Go client.
type EventStream interface {
	// Subscribe delivers events from fromOffset onwards, at least once.
	Subscribe(ctx context.Context, fromOffset uint64) (<-chan Event, error)
}
