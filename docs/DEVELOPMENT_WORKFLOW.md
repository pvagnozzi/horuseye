# 🛠️ Development Workflow

## 🎯 Purpose

Define the day-to-day engineering flow for HorusEye across feature work, validation, and release.

## 📌 Summary

HorusEye uses a GitFlow branch model with two automated CI/CD paths:

- **PR open/update** → lint, version computation, and test execution
- **Merged PR close** → multi-platform packaging and GitHub Release publication

## 📚 Index

1. Branch model
2. Local development flow
3. Pull request pipeline
4. Release pipeline
5. GitVersion build numbering

## 🌿 Branch Model

Primary branches:

- `main` for production-ready changes
- `dev` for integration work
- `stable` for release hardening

Supporting branches:

- `feature/*`
- `hotfix/*`
- `pull/*` / `pr/*`

## 🔄 Local Development Flow

1. Work from a feature branch.
2. Sync against `dev` or `stable` as appropriate.
3. Run `uv sync --extra dev`.
4. Run `uv run pytest` and `uv run ruff check src tests scripts`.
5. Open a PR for CI validation.

## 🧪 Pull Request Pipeline

`pr-tests.yml` runs automatically on PR open, reopen, synchronize, and ready-for-review:

1. checkout full history
2. compute GitVersion
3. validate script alignment
4. run Ruff
5. run the full test suite

## 🚀 Release Pipeline

`release-on-pr-close.yml` runs when a PR is merged and closed:

1. compute release version with GitVersion
2. build Windows, Linux, and macOS executables
3. package platform installers
4. publish artifacts to GitHub Release

## 🔢 GitVersion Build Numbering

GitVersion is configured for continuous deployment with branch-specific weights and file-version formatting. This gives every build a monotonically increasing version component while preserving GitFlow semantics.

## ✅ Quality Gates

No merge should bypass:

- style checks
- automated tests
- version computation
- release packaging validation
