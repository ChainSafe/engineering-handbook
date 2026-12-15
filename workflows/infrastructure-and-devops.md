# Infrastructure and DevOps

For all infrastructure, IaC, deployment topology, observability, on-call, and DevOps practice, the canonical source is **[`ChainSafe/infrastructure-general`](https://github.com/ChainSafe/infrastructure-general)**. This handbook does not duplicate it.

> **In one line:** Policy lives here; mechanics live in the infra repo. Start from its entry points, not from a map of its files.

## Why we defer here

`infrastructure-general` is the authoritative artifact for ChainSafe infrastructure. It is maintained by [@joshdougall](https://github.com/joshdougall) (Head of Infra) and changes weekly. It ships its own navigation for people and agents, so a copy of its layout here would only go stale.

The infra repo states the same split from its side: the handbook is the policy layer (what is allowed, who decides, when to stop), and the infra repo is the mechanics layer (how things are actually run). Where they overlap, the handbook wins on policy and the infra repo wins on procedure.

## Where to start

- **Agents:** read the infra repo's [`AGENTS.md`](https://github.com/ChainSafe/infrastructure-general/blob/main/AGENTS.md) before any task that touches infrastructure, IaC, deploys, observability, or production systems. It covers the repo layout, the Ansible and Terragrunt conventions, the commands, the local gates that sit alongside the handbook's, and the observability stack.
- **People:** start at the infra repo's [README](https://github.com/ChainSafe/infrastructure-general#readme). It lists the documentation and the associated repos, such as Kubernetes manifests and DNS.
- **Paged:** go to [`docs/runbooks/`](https://github.com/ChainSafe/infrastructure-general/tree/main/docs/runbooks). The decisions around a page (when to page, when to roll back, who approves) are in [`incident-response.md`](./incident-response.md).
- **Deploying:** the product's docs live under [`docs/projects/`](https://github.com/ChainSafe/infrastructure-general/tree/main/docs/projects). The decisions around a deploy (readiness, approvals, freezes) are in [`release-and-deploy.md`](./release-and-deploy.md).

Read the upstream file itself rather than paraphrasing it from memory. If you cannot find guidance for your scenario upstream, contact the on-call and [@joshdougall](https://github.com/joshdougall) before improvising.

## What stays in this handbook vs. defers upstream

This handbook keeps the **operator decision policy** layer:

- When to deploy vs. when to wait (see [`release-and-deploy.md`](./release-and-deploy.md)).
- When to page vs. when to investigate quietly (see [`incident-response.md`](./incident-response.md)).
- Who approves what.

Everything else (*how* to deploy, *how* to page, *how* to investigate) defers to `infrastructure-general`. If you want to add infra content to this handbook, add it to `infrastructure-general` instead.

## Coordination

[@joshdougall](https://github.com/joshdougall) is the upstream maintainer and a CODEOWNER for this page (see [`../.github/CODEOWNERS`](../.github/CODEOWNERS)).

The handbook links only to the infra repo's entry points (its `AGENTS.md`, README, and the `docs/runbooks/` and `docs/projects/` folders), so routine upstream restructuring does not break this page. If one of those entry points moves, this page updates, and a broken link here is a bug.

## Related

- [`incident-response.md`](./incident-response.md) — when to page, when to roll back, who approves recovery.
- [`release-and-deploy.md`](./release-and-deploy.md) — deploy readiness, approvals, and freezes.
- [`repo-and-ci-setup.md`](./repo-and-ci-setup.md) — per-repo hygiene that sits *under* the infra layer.
- [`../references/sources.md`](../references/sources.md) — full catalog of external canonical sources.
