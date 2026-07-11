---
name: "horuseye-dev"
description: "HorusEye development workflow: run, test, lint, type-check, and build commands for the edge-vision-platform Python project."
version: 1
created: "2026-07-11"
---

## When to Use

Use for any development task in the HorusEye repo:
running tests, linting, type-checking, building binaries or Docker images,
or setting up the dev environment.
Also covers the standard quality gate that must pass before any PR.

## Commands Reference

```bash
# ── Dev environment ──────────────────────────────────────────────
uv sync --group dev                # install all deps (dev + core)
uv sync --all-extras --group dev   # include ai + remote + telemetry

# ── Run ──────────────────────────────────────────────────────────
uv run horuseye --help             # CLI help
uv run horuseye                    # TLI interactive mode (no args)
uv run horuseye --mode cli         # explicit CLI mode
uv run python -m edge_vision       # run as module (same as above)

# ── Tests ────────────────────────────────────────────────────────
uv run pytest                      # full suite
uv run pytest -v                   # verbose output
uv run pytest -k "motion"          # filter by name
uv run pytest tests/test_config_manager.py -v   # single file
uv run pytest --cov=src/edge_vision --cov-report=term-missing  # with coverage

# ── Lint & format ────────────────────────────────────────────────
uv run ruff check src/ tests/      # lint (errors only)
uv run ruff check src/ tests/ --fix  # auto-fix safe issues
uv run ruff format src/ tests/     # format code

# ── Type-check ───────────────────────────────────────────────────
uv run mypy                        # strict check (config in pyproject.toml)
uv run mypy src/edge_vision/pipeline/  # specific module

# ── Build ────────────────────────────────────────────────────────
uv run pyinstaller horuseye.spec            # standard onefile binary
uv run pyinstaller edge-vision.spec         # edge-optimised binary
docker build -t horuseye:latest .           # Docker (x86_64)
docker buildx build --platform linux/arm64 -t horuseye:arm64 .  # ARM64
```

## Quality Gate (must pass before PR)

Run these in order; all must exit 0:

```bash
uv run pytest
uv run ruff check src/ tests/
uv run mypy
```

## Pitfalls

- Always use `uv run <cmd>` — never activate `.venv` manually or use bare `python`/`pytest`.
- `uv lock` must be re-run after any change to `pyproject.toml` dependencies.
- `mypy` is configured with `strict = true`; do not add `# type: ignore` to silence errors
  without an inline comment explaining why.
- `ruff` rules include `B` (bugbear) and `UP` (pyupgrade) — some auto-fixes change semantics;
  review them before committing.
- Camera-dependent tests require a real camera or proper mocks; CI uses mocked frames.

## Verification

- `uv run pytest` exits 0, all tests pass.
- `uv run ruff check src/ tests/` shows no issues.
- `uv run mypy` shows `Success: no issues found`.
