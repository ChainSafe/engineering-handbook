#!/usr/bin/env bash
# scripts/check-skills-sync.sh
#
# Verifies that the set of skills in `skills/` matches the set referenced in
# `llms.txt` and the set listed in the Claude Code plugin marketplace
# (`.claude-plugin/marketplace.json`). Drift between them is a CI failure —
# the index, the plugin, and the bundles ship together, not separately.
#
# Run from the repo root:
#   bash scripts/check-skills-sync.sh
#
# Exit codes:
#   0 — in sync.
#   1 — drift detected (skill present but not indexed, or indexed but missing).
#   2 — usage / environment error.

set -euo pipefail

cd "$(dirname "$0")/.."

if [[ ! -d skills ]]; then
    echo "ERROR: skills/ directory not found. Run from repo root." >&2
    exit 2
fi
if [[ ! -f llms.txt ]]; then
    echo "ERROR: llms.txt not found at repo root." >&2
    exit 2
fi
readonly MARKETPLACE=.claude-plugin/marketplace.json
if [[ ! -f "$MARKETPLACE" ]]; then
    echo "ERROR: $MARKETPLACE not found." >&2
    exit 2
fi

# Skills on disk: every directory under skills/ that contains a SKILL.md.
on_disk=$(
    for d in skills/*/; do
        if [[ -f "$d/SKILL.md" ]]; then
            basename "$d"
        fi
    done | sort -u
)

# Skills indexed in llms.txt: URLs of the form
#   .../skills/<name>/SKILL.md
in_index=$(
    grep -oE 'skills/[a-z0-9-]+/SKILL\.md' llms.txt \
        | awk -F'/' '{print $2}' \
        | sort -u
)

# Skills listed in the plugin marketplace: the bare array entries "./<name>"
# in the plugin's `skills` list (the plugin root is `skills/`). Anchoring to a
# line holding only the entry skips keyed values such as `"source": "./skills"`.
in_plugin=$(
    grep -E '^[[:space:]]*"\./[a-z0-9-]+",?[[:space:]]*$' "$MARKETPLACE" \
        | grep -oE '[a-z0-9-]+' \
        | sort -u
)

# Identify drift.
missing_from_plugin=$(comm -23 <(echo "$on_disk") <(echo "$in_plugin") || true)
missing_from_disk_plugin=$(comm -13 <(echo "$on_disk") <(echo "$in_plugin") || true)
missing_from_index=$(comm -23 <(echo "$on_disk") <(echo "$in_index") || true)
missing_from_disk=$(comm -13 <(echo "$on_disk") <(echo "$in_index") || true)

status=0

if [[ -n "$missing_from_index" ]]; then
    echo "ERROR: skill(s) present in skills/ but not indexed in llms.txt:"
    echo "$missing_from_index" | sed 's/^/  - /'
    status=1
fi

if [[ -n "$missing_from_disk" ]]; then
    echo "ERROR: skill(s) referenced in llms.txt but missing from skills/:"
    echo "$missing_from_disk" | sed 's/^/  - /'
    status=1
fi

if [[ -n "$missing_from_plugin" ]]; then
    echo "ERROR: skill(s) present in skills/ but not listed in $MARKETPLACE:"
    echo "$missing_from_plugin" | sed 's/^/  - /'
    status=1
fi

if [[ -n "$missing_from_disk_plugin" ]]; then
    echo "ERROR: skill(s) listed in $MARKETPLACE but missing from skills/:"
    echo "$missing_from_disk_plugin" | sed 's/^/  - /'
    status=1
fi

if [[ $status -eq 0 ]]; then
    count=$(echo "$on_disk" | wc -l | tr -d ' ')
    echo "OK: $count skills, all synced between skills/, llms.txt, and the plugin marketplace."
fi

exit $status
