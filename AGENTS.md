# git-hooks — agent guide

Personal collection of [pre-commit](https://pre-commit.com) hooks. Written with AI
assistance in part.

## Layout

- `.pre-commit-hooks.yaml` — public manifest; one entry per hook consumers can use.
- `.pre-commit-config.yaml` — hooks this repo runs on its own commits.
- `hooks/<name>/` — each hook's scripts.
- `ruff.toml` — lint/format config (tab indent, line length 120).
- `flake.nix` — dev shell (`nix develop`): pre-commit, mypy, ruff, uv, python+hy.

## Hooks run via pre-commit

`language: script`, so pre-commit executes the file by its shebang:
- plain `#!/usr/bin/env python` → uses the project's environment (its hy/ruff).
- `#!/usr/bin/env -S uv run --script` + a PEP 723 block → self-contained via uv.

## hy-stubgen

Generates `.pyi` stubs for `.hy` modules. Two variants, **both generated** — do not
edit them by hand:
- `gen_hy_stubs.py` — environment hy/ruff, argparse.
- `gen_hy_stubs_uv.py` — uv-isolated, typer + rich.

Both are built from shared blocks:
- `hooks/hy-stubgen/blocks/` — fragments (`header-*`, `imports-*`, `core`, `cli-*`).
- `hooks/hy-stubgen/build.py` — concatenates the blocks per variant and formats with
  ruff. Edit the blocks, then rebuild; never edit the generated files.

The `hy-stubgen-build` hook rebuilds the variants when blocks change.

## README

The Hooks table in `README.md` is generated from `.pre-commit-hooks.yaml` by
`hooks/gen-readme/gen_readme.py` (the `gen-readme` hook). Edit the manifest
descriptions, not the table.

## Conventions

- `gen_readme.py` runs via uv (for pyyaml).
- `build.py` uses the environment's ruff, so the variants it formats match what the
  repo's ruff hook expects (a uv-pinned ruff could drift and re-churn them).
- Keep hooks ruff-clean under `ruff.toml`.
