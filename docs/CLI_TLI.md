# 🖥️ HorusEye CLI and TLI

## 🎯 Purpose

Define the operational contract for HorusEye runtime modes and user interaction surfaces.

## 📌 Summary

HorusEye provides:

- **CLI mode** for automation and headless execution
- **TLI mode** for interactive monitoring with per-camera OpenCV visualization

When no runtime override is provided, HorusEye defaults to **TLI mode**.

## 📚 Index

1. Runtime modes
2. CLI usage
3. TLI layout
4. OpenCV camera visualization
5. Operational controls

## 🚀 Runtime Modes

| Mode | Primary usage | Output |
| --- | --- | --- |
| `cli` | Service / automation / scripts | Structured logs only |
| `tli` | Interactive operations | Rich terminal dashboard + OpenCV windows |

## 🧾 CLI Usage

```bash
uv run horuseye --mode cli --config config/settings.toml
```

### CLI options

1. `--config <path>`: settings file path (default `config/settings.toml`)
2. `--mode cli|tli`: explicit runtime mode
3. `--yolo-model <model>`: YOLO model override
4. `--poll-interval <seconds>`: polling cadence override
5. `--probe`: force camera probing and persist discovered sources

## 🎛️ TLI Layout

```mermaid
flowchart TB
    H[Animated HorusEye Header]
    B[Main Body]
    L[Bottom Runtime Log Window]
    H --> B --> L
    B --> S[Runtime Status]
    B --> C[Configured Camera List]
    B --> P[Pipeline and Processed Events]
```

### TLI behavior

- shows only configured camera entries (`cfg-*`) in the runtime panel
- keeps panel buffers independent (status, events, logs)
- renders runtime logs in the bottom panel

## 🎥 OpenCV Camera Visualization

For each configured camera, HorusEye opens one OpenCV window with synchronized split view:

- **left half**: latest original frame
- **right half**: latest YOLO-annotated frame (bounding regions + label + confidence)

If no YOLO output is available yet, the right half remains empty until the first processed frame is produced.

## ⚙️ Operational Controls

- stop runtime with `Ctrl+C`
- configure TLI behavior from `[tli]` in `config/settings.toml`
- enable/disable OpenCV preview with `tli.enable_opencv_preview`
