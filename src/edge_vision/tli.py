# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

"""Textual-like interactive terminal interface (TLI)."""

from __future__ import annotations

import logging
import sys
import time
from dataclasses import dataclass

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.theme import Theme


@dataclass(slots=True)
class TliStatus:
    """Snapshot of current runtime status rendered in terminal."""

    mode: str
    active_sources: list[str]
    model_name: str
    local_storage: str
    remote_storage: str
    last_event: str = "startup"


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
}


class TliController:
    """Render a professional themed TLI dashboard."""

    def __init__(
        self,
        theme_name: str,
        *,
        enable_emoji: bool = True,
        enable_ascii_art: bool = True,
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
        self._show_help_footer = show_help_footer
        self._console = Console(theme=_THEMES[theme_name], emoji=self._enable_emoji)
        if enable_emoji and not self._enable_emoji:
            self._logger.warning(
                "Unicode console not detected; emoji were disabled for TLI compatibility."
            )

    def render_once(self, status: TliStatus) -> None:
        title = "📡 Edge Vision Runtime" if self._enable_emoji else "Edge Vision Runtime"
        table = Table(title=title)
        table.add_column("Property", style="accent")
        table.add_column("Value", style="ok")
        table.add_row("Mode", status.mode)
        table.add_row("Theme", self._theme_name)
        table.add_row("YOLO model", status.model_name)
        table.add_row("Active cameras", ", ".join(status.active_sources) or "None")
        table.add_row("Local storage", status.local_storage)
        table.add_row("Remote storage", status.remote_storage)
        table.add_row("Last event", status.last_event)

        layout = Layout()
        layout.split_column(
            Layout(name="header", size=7),
            Layout(name="main"),
            Layout(name="footer", size=3),
        )
        layout["header"].update(self._render_header())
        layout["main"].update(Panel(table, border_style="accent", title=self._panel_title()))
        if self._show_help_footer:
            footer_text = "[meta]Press Ctrl+C to stop[/meta]"
        else:
            footer_text = "[meta]Live monitoring active[/meta]"
        layout["footer"].update(Panel(Text.from_markup(footer_text), border_style="meta"))
        self._console.print(layout)

    def _panel_title(self) -> str:
        return "🎛️ Professional TLI" if self._enable_emoji else "Professional TLI"

    def _render_header(self) -> Panel:
        if self._enable_ascii_art:
            art = (
                r"  ______    _            _   _ _     _             " "\n"
                r" |  ____|  | |          | | (_) |   (_)            " "\n"
                r" | |__   __| | __ _  ___| |_ _| |__  _ _ __   __ _ " "\n"
                r" |  __| / _` |/ _` |/ _ \ __| | '_ \| | '_ \ / _` |" "\n"
                r" | |___| (_| | (_| |  __/ |_| | |_) | | | | | (_| |" "\n"
                r" |______\__,_|\__, |\___|\__|_|_.__/|_|_| |_|\__, |" "\n"
                r"               __/ |                           __/ |" "\n"
                r"              |___/                           |___/ "
            )
            return Panel(Text(art, style="accent"), border_style="header")
        header = "🚀 Edge Vision Dashboard" if self._enable_emoji else "Edge Vision Dashboard"
        return Panel(Text(header, style="header"), border_style="header")

    def run_live(self, status: TliStatus, refresh_seconds: float = 2.0) -> None:
        while True:
            self._console.clear()
            try:
                self.render_once(status)
            except UnicodeEncodeError:
                self._logger.exception("Unicode output failed; switching TLI to ASCII-safe mode.")
                self._enable_emoji = False
                self._console = Console(theme=_THEMES[self._theme_name], emoji=False)
                self.render_once(status)
            time.sleep(refresh_seconds)


def _is_unicode_console() -> bool:
    encoding = (sys.stdout.encoding or "").lower()
    return "utf" in encoding
