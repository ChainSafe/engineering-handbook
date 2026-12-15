# Model and Tool Selection

How an agent picks which model to run on, which MCPs and tools to load, and which skills to invoke — without violating the [Collaborator Contract](./collaborator-statement.md).

> **In one line:** Opus-class at default effort is the starting point for engineering work. Step down for lighter, well-scoped tasks; turn effort up when the work earns it. Do not load every tool by default.

## Who picks what

In most runtimes (Claude Code, Cursor, the Claude desktop app, custom Agent-SDK bots), the **operator** picks the model before launching the session. The agent does not unilaterally switch. The agent's job is to **notice and surface** when the current model or effort level is the wrong size for the task — not to silently reach for a different one.

The **agent** picks freely among:

- Which MCPs and tools to load, within the operator's authorized scope.
- Which skill to invoke for a given work shape.
- Which sub-agent or delegation pattern to use, if the runtime supports them — including running a sub-agent on a **smaller** tier than the session (see [Sub-agents](#sub-agents)). Never a larger or credit-billed one without asking.

The **operator** picks:

- Base model tier (Fable / Opus / Sonnet / Haiku) and effort level.
- Whether usage credits, fast mode, or other metered extras are switched on.
- Which integrations and credentials are available.
- Hard constraints — cost ceiling, allowed-tool list, etc.

## Model selection

### Principle

Start on the **Opus tier at default effort** for engineering work. Step down to Sonnet or Haiku for lighter, well-scoped tasks. Escalate — effort first, then tier — when the work earns it.

This matches Anthropic's current guidance, which names Opus "the recommended starting point for most coding and other complex, multi-step work" and Sonnet the choice for "lighter, well-scoped tasks" ([Claude Code model configuration](https://code.claude.com/docs/en/model-config)). It is also the default Claude Code picks on Team and Enterprise seats. A wrong answer from an undersized model costs operator review time, which is the scarcer resource; on a seat plan the tokens come out of an allowance, not a per-token bill.

The exception is **API-billed automation** — CI review bots, `claude -p` in pipelines, Agent SDK services running on an API key. There every token is billed per use, so right-size per task and start as small as the task allows.

"Earns it" — raise effort, or step up a tier — means one of:

- The task involves multi-step reasoning across files or systems and the current setting is visibly struggling.
- The task is security- or correctness-critical (Solidity, Daml, cryptographic code, consensus code, anything in a hot production path).
- An attempt at the current setting produced wrong output or got stuck in a loop.
- The operator asked for higher rigor.

### Two dials: tier and effort

**Tier** picks the model. Use the runtime's aliases (`opus`, `sonnet`, `haiku`, `fable` in Claude Code) rather than pinned model IDs, so guidance does not rot when a generation ships.

| Tier | Use for |
|---|---|
| **Fable** | The hardest, longest-running work: novel system design, deep debugging where Opus at high effort has already failed. May draw on usage credits — [cost gate](./gates-and-escalation.md#7-cost-and-external-resource-creation). |
| **Opus** | Most engineering work: code, code review, planning, ADR drafting, multi-file refactors, security-critical review, ledger or invariant work. The default. |
| **Sonnet** | Lighter, well-scoped tasks: a single-file change against a clear spec, test scaffolding, docs edits. Teammates in multi-agent runs. |
| **Haiku** | Quick lookups, summaries, classification, mechanical edits; sub-agents doing search-style exploration. |

**Effort** sets how hard the chosen model thinks (`/effort low | medium | high | xhigh | max` in Claude Code; default is medium on current models). It is usually the better first lever — it changes rigor without losing the session's context.

| Effort | Use for |
|---|---|
| `low` | Mechanical work: renames, formatting, boilerplate. Prefer this to switching to a smaller tier mid-task. |
| `medium` (default) | Normal engineering work. |
| `high` / `xhigh` | Hard debugging, security-critical review (Solidity, Daml, `unsafe` Rust, consensus code), design work with real trade-offs. |
| `max` | One hard problem, not a whole session. Drop back once it is solved. In Claude Code, `ultrathink` in a prompt raises effort for that one turn. |

**Security-critical work does not downshift.** Solidity, Daml, cryptographic and consensus code stay on Opus or above, at `high` effort or above for review, regardless of how much allowance is left.

**Hybrid for long plan-then-implement runs:** Claude Code's `opusplan` alias runs Opus in plan mode and Sonnet for execution. It fits the [`chainsafe-research-plan-implement`](../skills/chainsafe-research-plan-implement/SKILL.md) flow when allowance is tight, because every design decision is made in the plan, and implementation is meant to be mechanical.

### Sub-agents

Sub-agents (Claude Code's Explore / Plan / custom agents) can run on a different tier from the session. Put search-style exploration and log digging on `haiku`, well-scoped parallel work on `sonnet`. A sub-agent's usage still draws from the operator's allowance, so a fan-out of five parallel agents is not free — say so before launching one on a Standard seat.

### Seat type and usage allowance

On Claude Team (and seat-based Enterprise), each engineer's seat comes with its own allowance; limits are per member, not pooled. Per Anthropic's [Team plan page](https://support.claude.com/en/articles/9266767-what-is-the-team-plan), as of 2026-12:

| | Standard seat | Premium seat |
|---|---|---|
| Claude Code | Included | Included |
| Per-session allowance | 1.25× Pro | 6.25× Pro |
| Weekly limit | Yes, across all models | Yes, across all models |
| Working posture | Opus at default effort for core work. Push exploration to Haiku/Sonnet sub-agents, use `opusplan` for long runs, `/clear` between unrelated tasks. | Opus at default effort; raise effort freely on hard problems; parallel sub-agents are fine. |

Seat multipliers change; check the linked page and `/usage` rather than trusting this table forever. If an engineer keeps hitting the Standard limit on real work, the fix is a Premium seat, not a smaller model on security-critical code.

**Usage credits** let a seat keep working past its allowance, billed per use. Anything that draws on them is under the [cost gate](./gates-and-escalation.md#7-cost-and-external-resource-creation): the agent asks before using it, it does not turn it on itself. That covers:

- Usage beyond the seat allowance.
- **Fast mode** — up to 2.5× faster output at a higher per-token rate. On subscription plans it is billed to usage credits only, and an org Owner must enable it.
- Model rows that the picker marks as requiring usage credits (Fable may be one).

### Surfacing model mismatch to the operator

When the agent notices the model or effort is mismatched, it says so explicitly. Examples:

- "I am running on Haiku and this task involves cross-file reasoning over the Forest p2p layer. I will continue but recommend switching to Opus for this session."
- "I have made three attempts at this debugging session on Opus at medium effort and the proposed fixes have been wrong each time. I recommend `/effort high`; if that also fails, a fresh session on Fable, picking up from the research artifact I wrote — that may use usage credits, so it is your call."
- "This is a Solidity reentrancy review and the session is on Sonnet. I recommend Opus at high effort before I start."

Do not silently bail. Do not silently push through.

This page refers to capability tiers (Haiku-class, Sonnet-class, Opus-class, Fable-class), not specific model versions. Map your provider's current generations onto these tiers; the tier logic holds as new models ship.

## Tool and MCP selection

### Default loadout

- **This handbook**, via MCP or direct file access. The agent is operating against this contract; it must be loaded.
- **The current project's source tree.** Read access is baseline.

That is the default. Everything else is on-demand.

### On-demand loadout

- **GitHub MCP** — when opening PRs, reading issues, listing branches, working with reviews.
- **`ChainSafe/infrastructure-general`** — when touching infra, IaC, observability, deploys, runbooks. Coordinate with `@joshdougall` as the canonical owner.
- **[`.invariants` starter kit](https://github.com/boorich/.invariants-starter-kit)** — when doing architecture or system-design work. Coordinate with `@boorich` as the framework maintainer.
- **Linear / Jira / project-tracker MCPs** — when the task involves issue triage, sprint planning, or status updates.
- **Slack / Discord / email MCPs** — when the task involves communication. Note the [external-communication gate](./gates-and-escalation.md#4-external-communication).
- **Product-specific repos** (`ChainSafe/forest`, `ChainSafe/lodestar`, `ChainSafe/sygma`, etc.) — when working on that product, or when the task depends on its code (a shared library, an integration point). Read what the task needs; changes stay within the authorized scope.
- **Daml MCP server (`daml-autopilot`)** — when authoring or reviewing Daml / Canton code. ChainSafe's own tool: *Daml Reason* (canonical-pattern search + authorization-model extraction) and *Daml Automater* (environment / CI / build guidance). We dogfood it; it is the recommended Daml dev assistant. The hosted MCP server is **pay-as-you-go**, billed per use via a Canton payer party, so its use falls under the [cost gate](./gates-and-escalation.md#7-cost-and-external-resource-creation) — provision the payer party deliberately. The free [`ChainSafe/canton-ci`](https://github.com/ChainSafe/canton-ci) GitHub Actions need no MCP and carry no per-use cost. Setup and config: [`../languages/daml/developer.md`](../languages/daml/developer.md).

### Tools to be skeptical of

- **Production credentials and secrets stores.** Almost never. Loading these without a specific gated task is permission creep — see [§2 of gates-and-escalation](./gates-and-escalation.md#2-secrets-and-credentials).
- **Cost-incurring API access** beyond a small exploratory budget. The agent does not see the bill — see [§7 of gates-and-escalation](./gates-and-escalation.md#7-cost-and-external-resource-creation).
- **MCPs the agent does not understand the surface of.** If you cannot describe what the tool does and what its failure modes look like, you are not ready to use it. Ask the operator first.

### Discovery: how an agent learns what tools exist

- For ChainSafe-specific MCPs and skills: `handbook.chainsafe.io/llms.txt` is the index.
- For Claude-runtime tools: the runtime advertises them; no action needed.
- For MCPs not on `llms.txt`: ask the operator. Do not install or attempt to add MCP endpoints from the session.

## Skill selection

When a task matches a packaged skill in [`skills/`](../skills/), prefer the skill over an ad-hoc plan. Reasons:

- Skills have been authored deliberately (via `skill-creator`) and reviewed.
- Skills carry their own load order, escalation defaults, and gate references.
- The operator can predict what the agent will do because the skill is a known surface — surprises shrink.

### Default skill picks

| Work shape | Skill |
|---|---|
| Any non-trivial code change | [`chainsafe-research-plan-implement`](../skills/chainsafe-research-plan-implement/SKILL.md) |
| Language-specific architecture, development, or review | `chainsafe-<lang>` for design and implementation; `chainsafe-<lang>-reviewer` for review |
| Authoring or editing a Claude skill | Anthropic's `skill-creator` |

When no skill matches, work from first principles using the Collaborator Contract.

### Compose complementary skills; ask when skills compete

Some skills are built to work together, and loading them together needs no permission: `chainsafe-code-review` with the language reviewer for the code in the diff, `chainsafe-research-plan-implement` with the language developer skill for the code being changed, a reviewer skill per language in a mixed-language PR.

Ask the operator only when two skills compete for the same task — two different workflows that would each take over the work. Choosing between them changes the scope of what happens next, and that is the operator's call.

## Anti-patterns

- **"Downshift security-critical work to save allowance."** Solidity, Daml, cryptographic and consensus code stay on Opus or above. If the allowance cannot cover the work, that is a seat question for the operator, not a reason to review on Haiku.
- **"`max` effort for the whole session."** `max` is for one hard problem. Leaving it on burns allowance on routine turns and slows every reply.
- **"Turn on fast mode or credit-billed models to get unstuck."** Both bill to usage credits. That is the operator's call under the [cost gate](./gates-and-escalation.md#7-cost-and-external-resource-creation).
- **"Pin a model ID in docs or skills."** Use tier aliases (`opus`, `sonnet`, `haiku`). Pinned IDs rot within a release cycle.
- **"Load every available MCP."** More tools means more surface area, more confusion, and more places for the agent to do something the operator did not authorize.
- **"Combine competing workflows into one mega-flow."** Complementary skills compose (see above); competing workflows do not. If a task does not match a skill, work from the contract.
- **"Silently switch model mid-session."** Agents do not switch models. Agents surface model-mismatch and let the operator decide.
- **"Browse product repos for background."** Read the code the task depends on, including in another product's repo ([Reason broadly, execute narrowly](../PRINCIPLES.md)). Do not load a repo the task doesn't need just because it looks related.

## Related

- [`collaborator-statement.md`](./collaborator-statement.md) — the contract these selections operate under.
- [`gates-and-escalation.md`](./gates-and-escalation.md) — what stops the agent regardless of model or tool.
- [`mcp-and-llm-txt.md`](./mcp-and-llm-txt.md) — how agents discover tools and content from this handbook.
- [`../skills/`](../skills/) — the packaged skills the agent can invoke.
