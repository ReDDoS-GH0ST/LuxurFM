from textual.widgets import Static
from textual.widget import Widget
from textual.app import ComposeResult
from textual.containers import Vertical


class LuxurFMDocumentation(Widget):
    can_focus = True

    def compose(self) -> ComposeResult:
        with Vertical(id="doc-container"):
            yield Static("LuxurFM Documentation", id="doc-title")
            yield Static("Advanced TUI file manager · v1.0", id="doc-subtitle")
            yield Static("─" * 60, classes="doc-divider")

            # ── Overview ──────────────────────────────────────────
            yield Static("[bold yellow]◆ OVERVIEW[/bold yellow]", classes="doc-section")
            yield Static(
                "LuxurFM is a rich terminal file manager with [bold]6 panels[/bold]:\n"
                "  [cyan]•[/cyan] Tree panel       — disk navigation (C:/, D:/)\n"
                "  [cyan]•[/cyan] Path bar         — direct path input\n"
                "  [cyan]•[/cyan] Files & dirs     — current folder contents\n"
                "  [cyan]•[/cyan] Metadata         — size, date, type, permissions\n"
                "  [cyan]•[/cyan] Preview          — file content (first 10 KB)\n"
                "  [cyan]•[/cyan] Tools            — Editor, Terminal, Docs\n",
                classes="doc-body",
            )

            yield Static("─" * 60, classes="doc-divider")

            # ── File Manager ──────────────────────────────────────
            yield Static("[bold yellow]◆ FILE MANAGER[/bold yellow]", classes="doc-section")
            yield Static(
                "  [bold cyan]Enter[/bold cyan]        open folder / file\n"
                "  [bold cyan]Backspace[/bold cyan]    go to parent folder\n"
                "  [bold cyan]Delete[/bold cyan]       delete selected item\n"
                "  [bold cyan]Double-click[/bold cyan] open folder or file (0.25 s)\n"
                "  [bold cyan]↑ / ↓[/bold cyan]        move selection\n",
                classes="doc-body",
            )

            yield Static("─" * 60, classes="doc-divider")

            # ── Editor ────────────────────────────────────────────
            yield Static("[bold yellow]◆ EDITOR[/bold yellow]  [dim](Ctrl+E)[/dim]", classes="doc-section")
            yield Static(
                "  [bold cyan]Ctrl+S[/bold cyan]       save file (new file → prompts name)\n"
                "  [bold cyan]Ctrl+E[/bold cyan]       open / close editor\n"
                "  [dim]Syntax highlighting: .py .js .html .css .cpp .go .java .sql …[/dim]\n",
                classes="doc-body",
            )

            yield Static("─" * 60, classes="doc-divider")

            # ── Terminal ──────────────────────────────────────────
            yield Static("[bold yellow]◆ TERMINAL[/bold yellow]  [dim](Ctrl+T)[/dim]", classes="doc-section")
            yield Static(
                "  [bold cyan]Ctrl+T[/bold cyan]       open / close terminal\n"
                "  [bold cyan]cd <path>[/bold cyan]    change directory (syncs with FM)\n"
                "  [bold cyan]pwd[/bold cyan]          print working directory\n"
                "  [bold cyan]clear[/bold cyan]        clear output\n"
                "  [bold cyan]help[/bold cyan]         open this documentation\n"
                "  [bold cyan]exit / quit[/bold cyan]  close terminal\n"
                "  [bold cyan]↑ / ↓[/bold cyan]        command history\n",
                classes="doc-body",
            )

            yield Static("─" * 60, classes="doc-divider")

            # ── Global ────────────────────────────────────────────
            yield Static("[bold yellow]◆ GLOBAL HOTKEYS[/bold yellow]", classes="doc-section")
            yield Static(
                "  [bold cyan]Ctrl+Q[/bold cyan]       exit application\n"
                "  [bold cyan]Ctrl+T[/bold cyan]       toggle terminal\n"
                "  [bold cyan]Ctrl+E[/bold cyan]       toggle editor\n"
                "  [bold cyan]?[/bold cyan]            toggle documentation\n"
                "  [bold cyan]Esc[/bold cyan]          close documentation\n",
                classes="doc-body",
            )

            yield Static("─" * 60, classes="doc-divider")
            yield Static(
                "[dim]Press [bold]Esc[/bold] or [bold]?[/bold] to close[/dim]",
                id="doc-footer",
            )

    def on_key(self, event):
        if event.key in ("escape", "question_mark"):
            self.app.toggle_doc()
            event.stop()