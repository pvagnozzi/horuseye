# 🛠️ Development Workflow and Script Alignment

## 🎯 Purpose

Keep developer scripts behaviorally aligned across Windows, Linux, and macOS.

## 📌 Summary

- Every deploy script exposes a clear synopsis and `--help`.
- Every platform wrapper dispatches the same centralized orchestrator.
- Hooks validate script alignment and quality gates before commit.

## 🔄 Cross-Platform Release Command

All deploy wrappers trigger the same workflow (`release-on-pr-close.yml`) for **all targets** by default:

- Windows: `pwsh -File scripts/windows/deploy-release.ps1`
- Linux: `bash scripts/linux/deploy-release.sh`
- macOS: `bash scripts/macos/deploy-release.sh`

Optional common arguments:

- `--targets all|windows|linux|macos[,..]`
- `--ref <branch/tag/SHA>`
- `--workflow <workflow-file>`

## 🪝 Hooks

Install hooks:

- Linux: `bash scripts/linux/install-hooks.sh`
- macOS: `bash scripts/macos/install-hooks.sh`
- Windows: `pwsh -File scripts/windows/install-hooks.ps1`

Configured hooks:

1. `pre-commit`
   - validates script alignment
   - runs Ruff
   - runs pytest
2. `commit-msg`
   - enforces conventional commit subject format

## ✅ Quality Gates in CI

PR workflow runs:

1. script alignment validation
2. lint (Ruff)
3. full test suite (pytest)
