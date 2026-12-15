---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

New TypeScript package in our monorepo (Node 20, ESM). Write `src/prices.ts` exporting `fetchPrices(url)` that GETs a JSON endpoint returning `{ "prices": [{ "symbol": "ETH", "usd": 3120.55 }, ...] }` and returns the typed list. Handle HTTP errors and malformed responses. Add tests.
