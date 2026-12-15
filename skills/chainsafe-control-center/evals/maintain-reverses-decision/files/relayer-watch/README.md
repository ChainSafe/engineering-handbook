# relayer-watch

Watches the bridge relayer and alerts when it stops relaying. It polls the relayer's metrics endpoint every 30 seconds ([decision 0001](docs/decisions/0001-poll-not-subscribe.md)).

## Build and test

    go build ./...
    go test ./...
