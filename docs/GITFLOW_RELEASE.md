# 🌿 GitFlow and Release Strategy

## 🎯 Purpose

Document the branch model, versioning rules, and release outputs for HorusEye.

## 📌 Summary

HorusEye follows GitFlow with automated CI/CD:

- PRs are validated on open/update
- merged PRs trigger platform builds and release publication
- GitVersion provides the semantic version and auto-incremented build metadata

## 📚 Index

1. Branch model
2. Versioning rules
3. Build numbering
4. Release outputs

## 🌱 Branch Model

| Branch | Role | Version behavior |
| --- | --- | --- |
| `main` | Production line | Patch releases |
| `dev` | Integration line | Minor + `alpha` pre-releases |
| `stable` | Release hardening | Patch + `rc` pre-releases |
| `feature/*` | Feature work | Inherited increment |
| `hotfix/*` | Urgent fixes | Patch + `beta` pre-releases |
| `pull/*` / `pr/*` | Pull request branches | Inherited increment + `pr` label |

## 🔢 Versioning Rules

- GitVersion reads branch name, commit history, and tag prefix.
- Release tags use `v<SemVer>`.
- Build metadata is auto-incremented through branch weights and the configured file-version format.
- The release workflow uses GitVersion output unless a manual override is provided.

## 🏗️ Release Outputs

When a merged PR reaches the release workflow, HorusEye builds:

- Windows one-file executable and installer
- Linux one-file executable and installer
- macOS one-file executable and installer

All artifacts are attached to the GitHub Release for the computed version.
