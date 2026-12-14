---
tags: [skill-creator]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

In today's sync (with Ana and Dmytro) we agreed to switch relayer-watch from polling to the relayer's v2 event stream, now that the relayer team ships at-least-once delivery with replay. Their changelog is in `files/relayer-watch/notes/relayer-v2-changelog.md`. Please make the change in `files/relayer-watch/`.
