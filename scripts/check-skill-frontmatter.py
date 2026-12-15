#!/usr/bin/env python3
"""scripts/check-skill-frontmatter.py

Verifies that every skills/*/SKILL.md has frontmatter that loads on every
Claude surface: Claude Code, claude.ai skill upload, and the Skills API.

The rules mirror skill-creator's quick_validate.py, which is what claude.ai
upload and package_skill.py enforce. Claude Code is more lenient (it ignores
unknown keys), so a skill can work locally and still be rejected on upload.
This check holds the stricter line so every skill stays portable.

Checks, per skill:
  - Frontmatter is present and parses as a YAML mapping. An unquoted ": "
    inside a plain-scalar description is the usual way this breaks.
  - Only portable keys: name, description, license, compatibility, metadata,
    allowed-tools. Claude Code-only keys (when_to_use, paths, model, effort,
    context, agent, hooks, argument-hint, disable-model-invocation,
    user-invocable, ...) are rejected because claude.ai upload refuses them.
  - name: kebab-case, at most 64 chars, matches its directory, and does not
    contain the reserved words "anthropic" or "claude".
  - description: non-empty string, at most 1024 chars, no angle brackets.
  - compatibility: at most 500 chars, if present.
  - metadata: a flat mapping of scalar values, if present.
  - The body links nothing outside the skill directory by relative path. An
    installed skill (~/.claude/skills, a plugin, claude.ai) has no handbook
    around it, so `../../workflows/x.md` dead-ends. Link handbook pages by
    absolute raw URL instead; files inside the skill dir may stay relative.

Run from anywhere:
  python3 scripts/check-skill-frontmatter.py

Requires PyYAML. Exit codes: 0 ok, 1 violations found, 2 usage/environment.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required (pip install pyyaml).", file=sys.stderr)
    sys.exit(2)

ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
RESERVED_WORDS = ("anthropic", "claude")
MAX_NAME = 64
MAX_DESCRIPTION = 1024
MAX_COMPATIBILITY = 500
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---(?:\n|\Z)", re.DOTALL)
# Inline links `](../x)` and reference definitions `[id]: ../x` that climb out
# of the skill directory.
ESCAPING_LINK_RE = re.compile(r"(?:\]\(|^\s*\[[^\]]+\]:\s*)<?(\.\./[^)\s>]*)", re.MULTILINE)


def check(skill_md: Path) -> list[str]:
    errors: list[str] = []
    text = skill_md.read_text(encoding="utf-8")

    match = FRONTMATTER_RE.match(text)
    if not match:
        return ["no YAML frontmatter (file must start with a '---' line)"]

    try:
        fm = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        first_line = str(exc).splitlines()[0]
        return [f"frontmatter is not valid YAML ({first_line}); quote the value or remove the ': '"]
    if not isinstance(fm, dict):
        return ["frontmatter must be a YAML mapping"]

    unexpected = sorted(set(fm) - ALLOWED_KEYS)
    if unexpected:
        errors.append(
            f"non-portable key(s) {', '.join(unexpected)}; claude.ai upload accepts only "
            f"{', '.join(sorted(ALLOWED_KEYS))}"
        )

    name = fm.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append("missing 'name'")
    else:
        name = name.strip()
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            errors.append(f"name '{name}' must be kebab-case (lowercase letters, digits, single hyphens)")
        if len(name) > MAX_NAME:
            errors.append(f"name is {len(name)} chars (limit {MAX_NAME})")
        if name != skill_md.parent.name:
            errors.append(f"name '{name}' does not match directory '{skill_md.parent.name}'")
        for word in RESERVED_WORDS:
            if word in name:
                errors.append(f"name contains reserved word '{word}'")

    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("missing or non-string 'description'")
    else:
        desc = desc.strip()
        if len(desc) > MAX_DESCRIPTION:
            errors.append(f"description is {len(desc)} chars (limit {MAX_DESCRIPTION}, over by {len(desc) - MAX_DESCRIPTION})")
        if "<" in desc or ">" in desc:
            errors.append("description contains '<' or '>' (claude.ai upload rejects angle brackets)")

    compat = fm.get("compatibility")
    if compat is not None:
        if not isinstance(compat, str):
            errors.append("'compatibility' must be a string")
        elif len(compat) > MAX_COMPATIBILITY:
            errors.append(f"compatibility is {len(compat)} chars (limit {MAX_COMPATIBILITY})")

    meta = fm.get("metadata")
    if meta is not None:
        if not isinstance(meta, dict):
            errors.append("'metadata' must be a mapping")
        else:
            nested = sorted(k for k, v in meta.items() if isinstance(v, (dict, list)))
            if nested:
                errors.append(f"metadata values must be scalars; nested: {', '.join(nested)}")

    body = text[match.end():]
    for link in ESCAPING_LINK_RE.finditer(body):
        line = text.count("\n", 0, match.end() + link.start()) + 1
        errors.append(
            f"line {line}: relative link '{link.group(1)}' leaves the skill directory; "
            "use https://raw.githubusercontent.com/ChainSafe/engineering-handbook/main/<path>"
        )

    return errors


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    skill_files = sorted((root / "skills").glob("*/SKILL.md"))
    if not skill_files:
        print("ERROR: no skills/*/SKILL.md files found.", file=sys.stderr)
        return 2

    failed = 0
    for skill_md in skill_files:
        for err in check(skill_md):
            print(f"ERROR: {skill_md.relative_to(root)}: {err}")
            failed = 1

    if not failed:
        print(f"OK: {len(skill_files)} skills, all with portable frontmatter and self-contained links.")
    return failed


if __name__ == "__main__":
    sys.exit(main())
