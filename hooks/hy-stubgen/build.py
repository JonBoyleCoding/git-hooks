#!/usr/bin/env python
"""Assemble the hy-stubgen variants from blocks/ and format with ruff.

Each variant is a list of block files concatenated in order, then run through
ruff (import sort + format). Pass --check to verify the outputs are up to date
without writing.
"""

import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
BLOCKS = HERE / "blocks"

VARIANTS = {
	"gen_hy_stubs.py": ["header-normal", "imports-shared", "imports-argparse", "core", "cli-argparse"],
	"gen_hy_stubs_uv.py": ["header-uv", "imports-shared", "imports-typer", "core", "cli-typer"],
}


def assemble(blocks: list[str]) -> str:
	return "\n".join((BLOCKS / b).read_text().strip("\n") for b in blocks) + "\n"


def ruff(text: str, path: Path) -> str:
	name = shlex.quote(str(path))

	for command in (
		f"ruff check --fix --select I --stdin-filename {name} -",
		f"ruff format --stdin-filename {name} -",
	):
		result = subprocess.run(shlex.split(command), input=text, capture_output=True, text=True, check=False)

		if result.stdout:
			text = result.stdout

	return text


def main() -> int:
	check = "--check" in sys.argv
	changed = []

	for out, blocks in VARIANTS.items():
		path = HERE / out
		new = ruff(assemble(blocks), path)
		old = path.read_text() if path.exists() else None

		if new != old:
			changed.append(out)

			if not check:
				path.write_text(new)

	if changed:
		verb = "out of date" if check else "rebuilt"
		print(f"hy-stubgen build: {verb}: {', '.join(changed)}", file=sys.stderr)
		return 1

	return 0


if __name__ == "__main__":
	raise SystemExit(main())
