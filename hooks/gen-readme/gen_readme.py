#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "pyyaml",
# ]
# ///
"""Regenerate the Hooks table in README.md from .pre-commit-hooks.yaml.

Replaces whatever is between the HOOKS markers. Exits non-zero if it changed
the file (so a pre-commit run fails and the README gets re-staged)."""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

START = "<!-- HOOKS:START -->"
END = "<!-- HOOKS:END -->"
MANIFEST = Path(".pre-commit-hooks.yaml")
README = Path("README.md")


def table(hooks: list[dict[str, str]]) -> str:
	rows = ["| Hook | Description |", "| --- | --- |"]

	for hook in hooks:
		desc = hook.get("description") or hook.get("name", "")
		rows.append(f"| `{hook['id']}` | {desc} |")

	return "\n".join(rows)


def main() -> int:
	hooks = yaml.safe_load(MANIFEST.read_text()) or []
	text = README.read_text()

	if START not in text or END not in text:
		print(f"README missing {START} / {END} markers", file=sys.stderr)
		return 1

	before = text.split(START)[0]
	after = text.split(END)[1]
	new = f"{before}{START}\n{table(hooks)}\n{END}{after}"

	if new != text:
		README.write_text(new)
		print("README hook table regenerated", file=sys.stderr)
		return 1

	return 0


if __name__ == "__main__":
	raise SystemExit(main())
