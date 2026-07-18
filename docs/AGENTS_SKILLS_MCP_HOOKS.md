# 🧠 Agents, Skills, MCP Servers, Hooks

## 🎯 Purpose

Provide a professional governance model for AI-assisted development in this repository.

## 👥 Agents

| Agent | Responsibility | Output |
|---|---|---|
| Architecture Agent | Maintains SOLID/OOP boundaries and contracts | Architecture updates |
| Detection Agent | Implements motion + YOLO processing logic | Detection services |
| Storage Agent | Implements local/remote storage adapters | Storage integrations |
| QA Agent | Builds unit/integration test coverage | Test suites |
| Docs Agent | Maintains professional Markdown docs and diagrams | Updated docs |

## 🧩 Skills

| Skill | Usage |
|---|---|
| Python engineering | Type-safe, testable, maintainable components |
| Edge optimization | Resource-aware workloads for Raspberry Pi Zero 2W |
| CV/AI integration | OpenCV + TensorFlow + YOLO pipeline reliability |
| DevOps packaging | Multi-stage Docker and reproducible builds |
| Documentation excellence | Clear, professional, visual `.md` artifacts |

## 🔌 MCP Server Plan

| MCP Server | Purpose |
|---|---|
| Filesystem MCP | Safe structured file operations |
| Git MCP | Repository-aware history and diff analysis |
| Docker MCP | Build and runtime orchestration support |
| HTTP MCP | Remote model and backend integration checks |

> Enable only required MCP servers per environment and keep least-privilege access.

## 🪝 Hooks

| Hook | Trigger | Action |
|---|---|---|
| Pre-commit hook | Before commit | Run `uv run ruff check` + targeted tests |
| Pre-push hook | Before push | Run full test profile for touched modules |
| Docs hook | Markdown updates | Validate links/headings/diagram syntax |
| Container hook | Docker changes | Build test for edge profile image |

## ✅ Policy Notes

- All automation messages and generated docs must be in English.
- Generated code must include copyright and MIT license header.
- Any architecture-impacting change must update docs and diagrams.
