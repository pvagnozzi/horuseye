# 🌿 GitFlow and Release Strategy

## 🎯 Purpose

Define a single, deterministic branch/version/release policy for all contributors.

## 📌 Summary

- Primary branches: `main`, `dev`, `stable`
- Semantic versioning via GitVersion (`GitVersion.yml`)
- Automated release pipeline at merged PR close

## 🌱 Branch Model

1. `main`
   - Production-ready line.
   - Patch increments by default.
   - Release tags are produced from merged pull requests.
2. `dev`
   - Integration branch for ongoing features.
   - Produces `alpha` pre-release versions.
3. `stable`
   - Release hardening branch.
   - Produces `rc` pre-release versions.

## 🔢 Versioning Rules

- GitVersion computes semantic version from branch + commit history.
- Tag format: `v<SemVer>`.
- PR release workflow uses computed `SemVer` unless manually overridden through workflow dispatch.

## 🏗️ Release Outputs

At release execution, pipeline builds:

- one-file executable (PyInstaller) for Windows
- one-file executable (PyInstaller) for Linux
- one-file executable (PyInstaller) for macOS
- setup installers for each platform

Artifacts are attached to GitHub Release.

