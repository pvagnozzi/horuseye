# 🖥️ HorusEye CLI and TLI Guide

## 🎯 Purpose

Document the runtime interaction modes for HorusEye: automation-first CLI and interactive multi-window TLI.

## 📌 Summary

HorusEye starts in **TLI mode by default** when no CLI overrides are provided.  
Use CLI mode for headless automation and scripted execution.

## 🚀 CLI Usage

```bash
uv run horuseye --mode cli --config config/settings.toml
```

### CLI Options

1. `--config <path>`: configuration file path (default `config/settings.toml`)
2. `--mode cli|tli`: explicit runtime mode override
3. `--yolo-model <model>`: YOLO model override
4. `--poll-interval <seconds>`: polling cadence override
5. `--probe`: force camera probing and save discovered sources

## 🎛️ TLI Usage

```bash
uv run horuseye --mode tli
```

### TLI Window Layout

```mermaid
flowchart TB
    H[Animated HorusEye Header]
    B[Main Body]
    L[Bottom Runtime Log Window]
    H --> B --> L
    B --> S[Status Panel]
    B --> C[Live Camera Center]
    B --> P[Pipeline Events Panel]
```

### TLI Features

- Animated ASCII-art HorusEye logo
- Modern `holo-vision` theme
- Center live camera previews in real time
- Dedicated panel buffers (independent scroll streams)
- Bottom live log panel for operational visibility

## 🎨 Branding and Build Assets

- Logo: `assets/branding/horuseye-logo.svg`
- Windows icon for PyInstaller: `assets/branding/horuseye.ico`
- Linux/macOS icon for PyInstaller: `assets/branding/horuseye.png`
