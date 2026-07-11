# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Textual-like interactive terminal interface (TLI)."""

from __future__ import annotations

import logging
import sys
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from math import ceil

import numpy as np
from rich.console import Console, Group
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

from edge_vision.types import DetectionArtifact
from edge_vision.utils.opencv_compat import (
    OpenCvPreviewError,
    preview_destroy_all_windows,
    preview_destroy_window,
    preview_is_available,
    preview_show,
)


@dataclass(slots=True)
class TliStatus:
    """Snapshot of current runtime status rendered in terminal."""

    mode: str
    active_sources: list[str]
    model_name: str
    local_storage: str
    remote_storage: str
    project_name: str = "HorusEye"
    last_event: str = "startup"
    recent_events: list[str] = field(default_factory=list)


_THEMES: dict[str, Theme] = {
    "professional-dark": Theme(
        {
            "header": "bold bright_white on #1f2937",
            "accent": "bold bright_cyan",
            "ok": "green",
            "warn": "yellow",
            "meta": "bright_black",
        }
    ),
    "neon-night": Theme(
        {
            "header": "bold bright_white on #111827",
            "accent": "bold #22d3ee",
            "ok": "#a3e635",
            "warn": "#f59e0b",
            "meta": "#94a3b8",
        }
    ),
    "amber-retro": Theme(
        {
            "header": "bold #fef3c7 on #451a03",
            "accent": "bold #fbbf24",
            "ok": "#fde68a",
            "warn": "#f59e0b",
            "meta": "#d6d3d1",
        }
    ),
    "holo-vision": Theme(
        {
            "header": "bold bright_white on #0b1020",
            "accent": "bold #38bdf8",
            "ok": "#22d3ee",
            "warn": "bold #fb7185",
            "meta": "#94a3b8",
        }
    ),
}


class TliLogHandler(logging.Handler):
    """Route log records into the TLI log window."""

    def __init__(self, controller: TliController) -> None:
        super().__init__()
        self._controller = controller

    def emit(self, record: logging.LogRecord) -> None:
        self._controller.append_log(self.format(record))


class TliController:
    """Render a modern multi-window TLI dashboard."""

    def __init__(
        self,
        theme_name: str,
        *,
        enable_emoji: bool = True,
        enable_ascii_art: bool = True,
        enable_opencv_preview: bool = True,
        show_help_footer: bool = True,
    ) -> None:
        if theme_name not in _THEMES:
            available = ", ".join(sorted(_THEMES))
            raise ValueError(f"Unknown TLI theme {theme_name!r}. Available: {available}.")
        self._logger = logging.getLogger(self.__class__.__name__)
        self._unicode_capable = _is_unicode_console()
        self._theme_name = theme_name
        self._enable_emoji = enable_emoji and self._unicode_capable
        self._enable_ascii_art = enable_ascii_art
        self._enable_opencv_preview = enable_opencv_preview and preview_is_available()
        self._show_help_footer = show_help_footer
        self._console = Console(theme=_THEMES[theme_name], emoji=self._enable_emoji)
        self._frames_by_source: dict[str, np.ndarray] = {}
        self._processed_frames: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        self._preview_windows: set[str] = set()
        self._pipeline_events: deque[str] = deque(maxlen=200)
        self._processed_lines: deque[str] = deque(maxlen=120)
        self._log_lines: deque[str] = deque(maxlen=500)
        self._lock = threading.RLock()
        self._tick = 0
        if enable_emoji and not self._enable_emoji:
            self._logger.warning(
                "Unicode console not detected; emoji were disabled for TLI compatibility."
            )
        if enable_opencv_preview and not self._enable_opencv_preview:
            self._logger.warning("OpenCV preview is disabled because GUI display is unavailable.")

    def append_log(self, line: str) -> None:
        with self._lock:
            self._log_lines.append(line)

    def push_camera_frame(self, source_id: str, frame: np.ndarray) -> None:
        with self._lock:
            self._frames_by_source[source_id] = frame
            event = f"{source_id}: frame updated at {time.strftime('%H:%M:%S')}"
            self._pipeline_events.appendleft(event)

    def mark_event(self, event: str) -> None:
        with self._lock:
            self._pipeline_events.appendleft(event)

    def push_processed_result(
        self,
        artifact: DetectionArtifact,
        original_frame: np.ndarray,
        annotated_frame: np.ndarray,
    ) -> None:
        detections = artifact.metadata.get("detections", [])
        det_count = len(detections) if isinstance(detections, list) else 0
        annotated = str(artifact.annotated_path) if artifact.annotated_path is not None else "n/a"
        json_path = str(artifact.json_path) if artifact.json_path is not None else "n/a"
        line = (
            f"{artifact.source_id} | detections={det_count} "
            f"| image={annotated} | json={json_path}"
        )
        with self._lock:
            self._processed_frames[artifact.source_id] = (original_frame, annotated_frame)
            self._processed_lines.appendleft(line)
            self._pipeline_events.appendleft(
                f"{artifact.source_id}: processed artifact ready at {time.strftime('%H:%M:%S')}"
            )
        self._render_processed_preview(artifact.source_id)

    def render_once(self, status: TliStatus) -> None:
        self._console.print(self._compose_layout(status))

    def _panel_title(self) -> str:
        return "🛰️ HorusEye TLI" if self._enable_emoji else "HorusEye TLI"

    def _render_header(self) -> Panel:
        if self._enable_ascii_art:
            art_frames = [
                [
                    "    _   _                        ______           ",
                    "   | | | |                      |  ____|          ",
                    "   | |_| | ___  _ __ _   _ ___  | |__  _   _  ___ ",
                    "   |  _  |/ _ \\| '__| | | / __| |  __|| | | |/ _ \\",
                    "   | | | | (_) | |  | |_| \\__ \\ | |___| |_| |  __/",
                    "   |_| |_|\\___/|_|   \\__,_|___/ |______\\__, |\\___|",
                    "                  .-============-.       __/ |     ",
                    "                 /   ◉      ◉    \\     |___/      ",
                    "                 \\_______◉_______/                ",
                ],
                [
                    "    _   _                        ______           ",
                    "   | | | |                      |  ____|          ",
                    "   | |_| | ___  _ __ _   _ ___  | |__  _   _  ___ ",
                    "   |  _  |/ _ \\| '__| | | / __| |  __|| | | |/ _ \\",
                    "   | | | | (_) | |  | |_| \\__ \\ | |___| |_| |  __/",
                    "   |_| |_|\\___/|_|   \\__,_|___/ |______\\__, |\\___|",
                    "                  .-============-.       __/ |     ",
                    "                 /   ◉      ◉    \\     |___/      ",
                    "                 \\______/◉\\______/                ",
                ],
                [
                    "    _   _                        ______           ",
                    "   | | | |                      |  ____|          ",
                    "   | |_| | ___  _ __ _   _ ___  | |__  _   _  ___ ",
                    "   |  _  |/ _ \\| '__| | | / __| |  __|| | | |/ _ \\",
                    "   | | | | (_) | |  | |_| \\__ \\ | |___| |_| |  __/",
                    "   |_| |_|\\___/|_|   \\__,_|___/ |______\\__, |\\___|",
                    "                  .-============-.       __/ |     ",
                    "                 /   ◉      ◉    \\     |___/      ",
                    "                 \\___◉______◉____/                ",
                ],
            ]
            art = "\n".join(art_frames[self._tick % len(art_frames)])
            return Panel(Text(art, style="accent"), border_style="header")
        header = "🚀 HorusEye Dashboard" if self._enable_emoji else "HorusEye Dashboard"
        return Panel(Text(header, style="header"), border_style="header")

    def run_live(self, status: TliStatus, refresh_seconds: float = 2.0) -> None:
        refresh_per_second = max(2, ceil(1.0 / max(refresh_seconds, 0.2)))
        with Live(
            self._compose_layout(status),
            console=self._console,
            refresh_per_second=refresh_per_second,
            screen=False,
        ) as live:
            try:
                while True:
                    self._tick += 1
                    self._render_opencv_previews(status.active_sources)
                    live.update(self._compose_layout(status), refresh=True)
                    time.sleep(refresh_seconds)
            except UnicodeEncodeError:
                self._logger.error(
                    "Unicode output failed; switching TLI to ASCII-safe mode "
                    "without resetting screen."
                )
                self.append_log("Unicode output failed: switched to ASCII-safe mode.")
                self._enable_emoji = False
                self._console = Console(theme=_THEMES[self._theme_name], emoji=False)
                while True:
                    self._tick += 1
                    self._render_opencv_previews(status.active_sources)
                    live.update(self._compose_layout(status), refresh=True)
                    time.sleep(refresh_seconds)
            finally:
                self._close_opencv_previews()

    def _compose_layout(self, status: TliStatus) -> Layout:
        with self._lock:
            frames = dict(self._frames_by_source)
            pipeline_lines = list(self._pipeline_events)
            processed_lines = list(self._processed_lines)
            log_lines = list(self._log_lines)
            status.last_event = pipeline_lines[0] if pipeline_lines else status.last_event

        layout = Layout()
        layout.split_column(
            Layout(name="header", size=11),
            Layout(name="body"),
            Layout(name="logs", size=11),
        )
        layout["body"].split_row(
            Layout(name="status", ratio=1),
            Layout(name="cameras", ratio=2),
            Layout(name="events", ratio=1),
        )

        layout["header"].update(self._render_header())
        layout["status"].update(self._render_status_panel(status))
        layout["cameras"].update(self._render_cameras_panel(status, frames))
        layout["events"].update(self._render_events_panel(status, pipeline_lines, processed_lines))
        layout["logs"].update(self._render_logs_panel(log_lines))
        return layout

    def _render_status_panel(self, status: TliStatus) -> Panel:
        title = "📡 Runtime" if self._enable_emoji else "Runtime"
        table = Table(title=title, show_header=False, box=None, pad_edge=False)
        table.add_column("name", style="accent")
        table.add_column("value", style="ok")
        table.add_row("Project", status.project_name)
        table.add_row("Mode", status.mode.upper())
        table.add_row("Theme", self._theme_name)
        table.add_row("YOLO", status.model_name)
        table.add_row("Cameras", ", ".join(status.active_sources) or "none")
        table.add_row("Local store", status.local_storage)
        table.add_row("Remote store", status.remote_storage)
        table.add_row("Last event", status.last_event)
        return Panel(table, border_style="accent", title=self._panel_title())

    def _render_cameras_panel(self, status: TliStatus, frames: dict[str, np.ndarray]) -> Panel:
        if not status.active_sources:
            return Panel(
                Text("No camera configured.\nRun with --probe to discover sources.", style="warn"),
                border_style="warn",
                title="🎞️ Camera Streams" if self._enable_emoji else "Camera Streams",
            )

        stream_panels: list[Panel] = []
        for source in status.active_sources:
            frame = frames.get(source)
            if frame is None:
                preview = Text("waiting for first frame...", style="meta")
            else:
                shape = f"{frame.shape[1]}x{frame.shape[0]}"
                preview_mode = "OpenCV live window"
                preview = Text(f"{preview_mode}\nresolution: {shape}", style="ok")
            stream_panels.append(Panel(preview, title=f"{source}", border_style="meta"))

        grid = Table.grid(expand=True)
        grid.add_column(ratio=1)
        grid.add_column(ratio=1)
        row: list[Panel] = []
        for panel in stream_panels:
            row.append(panel)
            if len(row) == 2:
                grid.add_row(*row)
                row = []
        if row:
            row.append(Panel(Text(""), border_style="meta"))
            grid.add_row(*row)

        return Panel(
            grid,
            border_style="accent",
            title=(
                "🎞️ Live Camera Center (OpenCV)"
                if self._enable_emoji
                else "Live Camera Center (OpenCV)"
            ),
        )

    def _render_events_panel(
        self,
        status: TliStatus,
        pipeline_lines: list[str],
        processed_lines: list[str],
    ) -> Panel:
        events = status.recent_events + pipeline_lines
        visible_events = events[:8] if events else ["pipeline idle"]
        processed_block = processed_lines[:8] if processed_lines else ["no processed artifacts yet"]
        content = (
            "[bold]Pipeline[/bold]\n"
            + "\n".join(visible_events)
            + "\n\n[bold]Processed[/bold]\n"
            + "\n".join(processed_block)
        )
        return Panel(
            Text.from_markup(content, style="meta"),
            border_style="meta",
            title="⚙️ Pipeline + Processed" if self._enable_emoji else "Pipeline + Processed",
        )

    def _render_logs_panel(self, log_lines: list[str]) -> Panel:
        visible = log_lines[-14:] if log_lines else ["log buffer empty"]
        footer = (
            "[meta]Ctrl+C to stop | each panel keeps an independent scrolling buffer[/meta]"
            if self._show_help_footer
            else "[meta]Live monitoring active[/meta]"
        )
        return Panel(
            Group(Text("\n".join(visible), style="ok"), Text.from_markup(footer)),
            border_style="header",
            title="🧾 Runtime Logs" if self._enable_emoji else "Runtime Logs",
        )

    def _render_opencv_previews(self, sources: list[str]) -> None:
        if not self._enable_opencv_preview:
            return
        with self._lock:
            frames = dict(self._frames_by_source)
            processed_frames = dict(self._processed_frames)
        active_windows: set[str] = set()
        for source_id in sources:
            frame = frames.get(source_id)
            processed_pair = processed_frames.get(source_id)
            if processed_pair is not None:
                frame = self._compose_processed_preview(*processed_pair)
            if frame is None:
                continue
            window_name = f"HorusEye Camera | {source_id}"
            active_windows.add(window_name)
            try:
                preview_show(window_name, frame)
            except OpenCvPreviewError:
                self._logger.exception("OpenCV preview failed and was disabled.")
                self.append_log(
                    "OpenCV preview failed; continuing with terminal dashboard "
                    "without clearing view."
                )
                self._enable_opencv_preview = False
                self._close_opencv_previews()
                return
        stale_windows = self._preview_windows - active_windows
        for window_name in stale_windows:
            try:
                preview_destroy_window(window_name)
            except OpenCvPreviewError:
                self._logger.exception("Failed to close stale OpenCV window %s.", window_name)
                self.append_log(f"Failed to close OpenCV window: {window_name}")
        self._preview_windows = active_windows

    def _render_processed_preview(self, source_id: str) -> None:
        if not self._enable_opencv_preview:
            return
        with self._lock:
            pair = self._processed_frames.get(source_id)
        if pair is None:
            return
        try:
            preview_show(f"HorusEye Camera | {source_id}", self._compose_processed_preview(*pair))
        except OpenCvPreviewError:
            self._logger.exception("OpenCV processed preview failed and was disabled.")
            self.append_log(
                "OpenCV processed preview failed; continuing with terminal dashboard."
            )
            self._enable_opencv_preview = False
            self._close_opencv_previews()

    def _close_opencv_previews(self) -> None:
        if not self._preview_windows:
            return
        try:
            preview_destroy_all_windows()
        except OpenCvPreviewError:
            self._logger.exception("Failed to close OpenCV windows during TLI shutdown.")
            self.append_log("Failed to close all OpenCV windows during shutdown.")
        self._preview_windows.clear()

    def _compose_processed_preview(
        self,
        original_frame: np.ndarray,
        annotated_frame: np.ndarray,
    ) -> np.ndarray:
        if original_frame.shape != annotated_frame.shape:
            annotated_frame = _resize_like(annotated_frame, original_frame.shape)
        return np.concatenate([original_frame, annotated_frame], axis=1)


def _is_unicode_console() -> bool:
    encoding = (sys.stdout.encoding or "").lower()
    return "utf" in encoding


def _resize_like(frame: np.ndarray, target_shape: tuple[int, ...]) -> np.ndarray:
    target_height, target_width = target_shape[:2]
    if frame.shape[:2] == (target_height, target_width):
        return frame
    y_idx = np.linspace(0, frame.shape[0] - 1, target_height).astype(np.int32)
    x_idx = np.linspace(0, frame.shape[1] - 1, target_width).astype(np.int32)
    return frame[y_idx][:, x_idx]
