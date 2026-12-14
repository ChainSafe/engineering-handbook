# Control Center templates

Starting skeletons. Delete any section with nothing true to say, and add sections the project needs. A short document that is right beats a complete one that is padded.

## Contents

- [AGENTS.md](#agentsmd)
- [CLAUDE.md](#claudemd)
- [README navigation section](#readme-navigation-section)
- [ARCHITECTURE.md](#architecturemd)
- [Decision record](#decision-record)
- [OPERATIONS.md](#operationsmd)
- [Handoff](#handoff)

## AGENTS.md

```markdown
# AGENTS.md

<One or two sentences: what this repository is and who uses it.>

## Constraints
- <Hard rules: what must never happen here, and why. Link the source of each rule.>

## Build and test
<Link the README section if it already lists the commands. Otherwise list them here and nowhere else.>

## Workflows
- Substantive changes follow <link to research-plan-implement or the team's process>.

## Related repositories
- <repo> — <relationship, confirmed by whom or by which doc>

## Where knowledge lives
- Architecture: docs/ARCHITECTURE.md (the system as it is now).
- Decisions: docs/decisions/, one numbered file per decision, written in the PR that makes it. A reversal is a new record that supersedes the old one; on the old one, only the status line changes.
- Plans: when work ships, its plan moves to records/plans/<date>-<topic>.md.
- Operations: <link, often to the infrastructure repo>
```

## CLAUDE.md

```markdown
@AGENTS.md

<Only guidance specific to Claude Code, if any. Otherwise leave just the import.>
```

## README navigation section

```markdown
## Where things are

| Looking for | Go to |
|---|---|
| How the system fits together | docs/ARCHITECTURE.md |
| Why it is built this way | docs/decisions/ |
| How it is deployed and run | <link> |
```

## ARCHITECTURE.md

```markdown
# Architecture

Status: describes <commit or date>. Proposed parts are marked **(proposed)**.

## Overview
<A paragraph, and a diagram if one helps.>

## Components
| Component | Responsibility | Lives in | Depends on |
|---|---|---|---|

## Data flow
<The main paths, in order.>

## Trust boundaries
<Where input stops being trusted, and what checks it.>

## Failure modes
<What breaks, what users see, what recovers it.>

## Known gaps
<What is uncertain or not yet verified.>
```

## Decision record

File as `docs/decisions/NNNN-<short-title>.md`.

```markdown
# NNNN. <Decision title>

Date: <YYYY-MM-DD> · Status: accepted | superseded by NNNN · Supersedes: <NNNN, or none> · Agreed by: <who, where>

## Context
<The problem and the constraints at the time.>

## Decision
<What we chose.>

## Alternatives
<What else was considered, and why it lost.>

## Consequences
<Trade-offs accepted, follow-up work, what becomes harder.>

## Assumptions and when to revisit
<What would have to change for this decision to be wrong.>
```

## OPERATIONS.md

```markdown
# Operations

Mechanics owned elsewhere are linked, not copied: <infrastructure repo link>.

## Build and release
## Configuration
<Each setting, its default, and where it is set. Name where secrets live, never their values.>
## Monitoring
<Dashboards and alerts, and what each alert means.>
## Troubleshooting and recovery
<Known failure, symptom, fix. Mark each fix as observed or untested.>
```

## Handoff

File as `records/handoffs/<YYYY-MM-DD>-<topic>.md`, or put it in `plan.md` when the work follows research-plan-implement.

```markdown
# Handoff: <topic> — <YYYY-MM-DD>

## Goal
## Verified state
- <fact> — verified by <command, test or PR>, <when>
## Assumed, not verified
## Done / not done
## Decisions
- <decision> — <why> (link)
## Tried and failed
- <approach> — <why it failed>
## Open questions
## Next action
<One concrete step.>
```
