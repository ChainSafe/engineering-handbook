# relayer-watch

This is relayer-watch. It watches the bridge relayer and alerts when it stops relaying.

## Build

Run `go build ./...` to build and `go test ./...` to test.

## Notes

- The relayer exposes /metrics on port 9102.
- We poll every 30 seconds.
- Alerts go to PagerDuty through Alertmanager.
- Deploys happen through the ansible playbook in ChainSafe/infrastructure-general (ansible/general/playbooks/relayer-watch.yml): run it with --check first, then without.
- We decided in March to poll instead of subscribing to relayer events, because the event stream drops messages under load. Don't switch to subscriptions.
- The staging relayer is flaky; ignore staging alerts on Mondays when it is redeployed.
- Use table-driven tests.
