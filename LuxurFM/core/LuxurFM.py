import os
import sys
import time
import pathlib
from time import sleep
from rich.text import Text
from textual.app import App, ComposeResult
from termcolor import colored
from datetime import datetime
from textual.widgets import *
from textual.containers import Horizontal, Vertical
from base import forbidden_extensions

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.Terminal import LuxurFMTerminal
from tools.Documentation import LuxurFMDocumentation
from tools.Editor import LuxurFMEditor


def greeting_animation(text=colored("Starting the Luxury File Manager...................", "yellow"),
                       delay=0.05):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        sleep(delay)

    sleep(1)
    sys.stdout.write('\r')
    sys.stdout.write(' ' * len(text))
    sys.stdout.write('\r')
    sys.stdout.write(text + colored("Done\n", "yellow"))
    sys.stdout.flush()
    sleep(1)
    os.system("cls" if os.name == "nt" else "clear")


class LuxurFM(App):
    TITLE = "Luxury File Manager v1.0"
    CSS_PATH = [
        "../styles/main.css",
        "../styles/editor.css",
        "../styles/terminal.css",
        "../styles/doc.css",
    ]

    def compose(self) -> ComposeResult:
        yield Header(name="Luxury File Manager v1.0")

        with Horizontal(id="path-bar"):
            yield Input(placeholder="Path...", id="path-input")
        yield Input(placeholder="", id="confirm-input")

        with Horizontal(id="main-content"):
            with Vertical(id="tree-panel"):
                yield DirectoryTree("C:/", classes="tree", id="tree-disk-c")
                yield DirectoryTree("D:/", classes="tree", id="tree-disk-d")

            with Vertical(id="files-dirs-panel"):
                yield DataTable(id="files-dirs-list")
            with Vertical(id="info-panel"):
                with Horizontal(id="metadata-panel"):
                    yield RichLog(id="metadata")
                yield Static("─" * 23, id="divider-line")
                with Vertical(id="preview-panel"):
                    yield RichLog(id="preview")
        yield LuxurFMDocumentation(id="documentation")
        yield LuxurFMEditor(id="editor-panel")
        yield LuxurFMTerminal(id="terminal-panel")

    def on_mount(self):
        table = self.query_one("#files-dirs-list", DataTable)
        table.cursor_type = "row"
        table.add_column("Name", key="name", width=25)
        table.add_column("Date", width=20)
        table.add_column("Type", width=10)
        table.add_column("Size", width=15)

        self._pending_create_path = None
        self._pending_save_text = None
        self._save_stage = None

        self.last_click_time = 0
        self.current_dir = "C:/"

        treeC = self.query_one("#tree-disk-c", DirectoryTree)
        treeD = self.query_one("#tree-disk-d", DirectoryTree)

        treeC.root.label = "Windows (C:)"
        treeD.root.label = "Data (D:)"

        self.update_files_dirs_table(self.current_dir)

        table.focus()

    def handle_confirm(self, value):
        confirm = self.query_one("#confirm-input", Input)
        confirm.remove_class("visible")

        # === Сохранение: подтверждение ===
        if self._save_stage == "ask_confirm":
            answer = value.strip().lower()
            if answer in ("yes", "y"):
                self._save_stage = "ask_name"
                confirm.placeholder = "File name: "
                confirm.value = ""
                confirm.add_class("visible")
                confirm.focus()
                return
            else:
                self._save_stage = None
                self._pending_save_text = None
                editor = self.query_one("#editor-panel", LuxurFMEditor)
                editor.remove_class("visible")
                self.query_one("#path-input", Input).focus()
                return

        if self._save_stage == "ask_name":
            name = value.strip()
            if not name:
                self.notify("Please enter a file name", severity="error")
                confirm.placeholder = "File name: "
                confirm.value = ""
                confirm.add_class("visible")
                confirm.focus()
                return

            new_path = os.path.join(self.current_dir, name)
            if os.path.exists(new_path):
                self.notify(f'File "{name}" already exists', severity="error")
                confirm.placeholder = "File name: "
                confirm.value = ""
                confirm.add_class("visible")
                confirm.focus()
                return

            try:
                pathlib.Path(new_path).write_text(self._pending_save_text, encoding="utf-8")
                editor = self.query_one("#editor-panel", LuxurFMEditor)
                editor.file_path = new_path
                editor.query_one("#file-name", Static).update(f"File: {new_path}")
                editor.is_saved = True
                self.notify(f"Saved: {new_path}", severity="information", timeout=2)
            except Exception as e:
                self.notify(f"Cannot save: {e}", severity="error")

            self._save_stage = None
            self._pending_save_text = None
            self.query_one("#path-input", Input).focus()
            return

        # === Создание файла (старая логика) ===
        answer = value.strip().lower()
        if answer == "yes" and self._pending_create_path:
            try:
                pathlib.Path(self._pending_create_path).touch()
                editor = self.query_one("#editor-panel", LuxurFMEditor)
                editor.open_file(self._pending_create_path)
                editor.add_class("visible")
                self.call_after_refresh(
                    editor.query_one("#main-text-area", TextArea).focus
                )
            except Exception as e:
                self.notify(f"Cannot create file: {e}", severity="error")

        self._pending_create_path = None
        self.query_one("#path-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted):
        if event.input.id == "confirm-input":
            self.handle_confirm(event.value)
            return

        if event.input.id != "path-input":
            return

        input_path = self.query_one("#path-input", Input)
        path = input_path.value

        if path in ("exit", "EXIT", "quit", "QUIT"):
            self.exit()
            return
        elif path in ("cmd", "CMD", "terminal", "term", "TERMINAL", "TERM"):
            self.toggle_terminal()
            return
        elif path.lower().startswith(("editor", "edit")):
            parts = path.split(maxsplit=1)
            filename = parts[1].strip() if len(parts) > 1 else ''
            full_path = os.path.join(self.current_dir, filename) if filename else ""
            self.open_file_in_editor(full_path)
            return

        self.update_files_dirs_table(path)

    def open_file_in_editor(self, path: str):
        editor = self.query_one("#editor-panel", LuxurFMEditor)
        ext = pathlib.Path(path).suffix if path else ""

        if not path:
            editor.new_file()
            editor.add_class("visible")
            return
        if ext in forbidden_extensions:
            self.notify(f"It's impossible to open file with extension \"{ext}\"", severity="error")
            return
        if not os.path.exists(path):
            self.ask_create_file(path)
            return
        if os.path.isdir(path):
            self.notify(f"\"{path}\" is folder", severity="error")
            return

        editor.open_file(path)
        editor.add_class("visible")

    def ask_create_file(self, path):
        self._pending_create_path = path
        confirm = self.query_one("#confirm-input", Input)
        confirm.placeholder = f'File "{path}" does not exist. Create it (yes/no)?'
        confirm.value = ""
        confirm.add_class("visible")
        confirm.focus()

    def ask_save(self):
        editor = self.query_one("#editor-panel", LuxurFMEditor)
        self._pending_save_text = editor.query_one("#main-text-area", TextArea).text
        self._save_stage = "ask_confirm"

        confirm = self.query_one("#confirm-input", Input)
        confirm.placeholder = "Save file (yes/no)?"
        confirm.value = ""
        confirm.add_class("visible")
        confirm.focus()

    def toggle_terminal(self):
        term = self.query_one("#terminal-panel", LuxurFMTerminal)
        if term.has_class("visible"):
            term.remove_class("visible")
            self.query_one("#path-input").focus()
        else:
            term.add_class("visible")
            term.term_input.focus()

    def toggle_editor(self):
        editor = self.query_one("#editor-panel", LuxurFMEditor)
        if editor.has_class("visible"):
            editor.remove_class("visible")
            self.query_one("#path-input").focus()
        else:
            editor.new_file()
            editor.add_class("visible")
            self.call_after_refresh(editor.query_one("#main-text-area", TextArea).focus)

    def toggle_doc(self):
        documentation = self.query_one("#documentation", LuxurFMDocumentation)
        if documentation.has_class("visible"):
            documentation.remove_class("visible")
            self.query_one("#path-input").focus()
        else:
            documentation.add_class("visible")
            documentation.focus()

    def on_directory_tree_file_selected(self, event: DirectoryTree.FileSelected):
        path = event.path
        self.show_metadata(str(path))
        if os.path.isfile(path):
            self.read_file(path)

    def on_directory_tree_directory_selected(self, event: DirectoryTree.DirectorySelected):
        path = event.path
        self.update_files_dirs_table(str(path))
        input_path = self.query_one("#path-input", Input)
        input_path.value = str(path)

    def format_size(self, size):
        units = ('B', 'KB', 'MB', 'GB', 'TB', 'PB')
        i = 0
        while size >= 1024 and i < len(units) - 1:
            size /= 1024
            i += 1
        return f"{size:.1f} {units[i]}" if i else f"{int(size)} B"

    def show_metadata(self, obj):
        metadata = self.query_one("#metadata", RichLog)
        metadata.clear()
        if os.path.exists(obj):
            data = os.stat(obj)
            name = os.path.basename(obj)
            size = self.format_size(data.st_size)
            date = self.format_date(obj)
            type = "📁 Folder" if os.path.isdir(obj) else "📄 File"
            permissions = oct(data.st_mode)[-3:]
            metadata.write(f"Name: {name}")
            metadata.write(f"Size: {size}")
            metadata.write(f"Change date: {date}")
            metadata.write(f"Type: {type}")
            metadata.write(f"Permissions: {permissions}")
            metadata.refresh()
        else:
            metadata.write("❌ The object wasn't found")
            metadata.refresh()

    def on_data_table_row_selected(self, event: DataTable.RowSelected):
        table = event.data_table
        cursor_row = table.cursor_row
        if cursor_row is None:
            return
        row_data = table.get_row_at(cursor_row)

        if row_data:
            name = str(row_data[0])
            full_path = os.path.join(self.current_dir, name)

            self.show_metadata(full_path)

            if os.path.isfile(full_path):
                self.read_file(full_path)
            else:
                preview = self.query_one("#preview", RichLog)
                preview.clear()
                preview.write("📁 This object is folder!")

            current_time = time.time()
            if current_time - self.last_click_time < 0.25:
                if os.path.isfile(full_path):
                    self.open_file_in_editor(full_path)
                else:
                    self.update_files_dirs_table(full_path)
                    input_path = self.query_one("#path-input", Input)
                    input_path.value = full_path

            self.last_click_time = current_time

    def on_key(self, event):
        if event.key == "ctrl+q":
            self.exit()
            event.stop()
            return

        if event.key == "ctrl+t":
            self.toggle_terminal()
            event.stop()
            return
        if event.key == "ctrl+e":
            self.toggle_editor()
            event.stop()
            return
        if event.key == "question_mark":
            self.toggle_doc()
            event.stop()
            return
        if event.key == "enter":
            table = self.query_one("#files-dirs-list", DataTable)
            if table.has_focus:
                cursor_row = table.cursor_row
                if cursor_row is not None:
                    row_data = table.get_row_at(cursor_row)
                    if row_data:
                        name = str(row_data[0])
                        full_path = os.path.join(self.current_dir, name)  # ← ИСПРАВЛЕНО
                        if os.path.isdir(full_path):
                            self.update_files_dirs_table(full_path)
                            input_path = self.query_one("#path-input", Input)
                            input_path.value = full_path
        dtable = self.query_one("#files-dirs-list", DataTable)
        if event.key == "backspace" and dtable.has_focus:
            parent_path = os.path.dirname(self.current_dir)  # ← ИСПРАВЛЕНО

            if parent_path and parent_path != self.current_dir:
                if os.path.exists(parent_path):
                    self.update_files_dirs_table(parent_path)
                    input_path = self.query_one("#path-input", Input)
                    input_path.value = parent_path
                else:
                    self.notify("Cannot go back from root folder", severity="error", timeout=2)
            else:
                self.notify("Already at root folder", severity="information", timeout=2)
        if event.key == "delete" and dtable.has_focus:
            row = dtable.cursor_row
            if row is None:
                return
            row_data = dtable.get_row_at(row)
            if not row_data:
                return
            name = str(row_data[0])
            path = os.path.join(self.current_dir, name)

            try:
                if os.path.isdir(path):
                    os.rmdir(path)
                else:
                    os.remove(path)
            except PermissionError:
                self.notify(f"Error: access denied, cannot delete \"{name}\"", severity="error")
            except FileNotFoundError:
                self.notify("Error: no such file", severity="error")
            except NotADirectoryError:
                self.notify("Error: no such directory", severity="error")
            except Exception as e:
                self.notify(f"Error: {e}", severity="error")
            self.update_files_dirs_table(self.current_dir)
            event.stop()
            return

    def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted):
        table = event.data_table

        if event.row_key is None:
            return

        try:
            row_data = table.get_row(event.row_key)
        except Exception:
            return

        if row_data:
            name = str(row_data[0])
            full_path = os.path.join(self.current_dir, name)

            self.show_metadata(full_path)

            if os.path.isfile(full_path):
                self.read_file(full_path)
            else:
                preview = self.query_one("#preview", RichLog)
                preview.clear()
                preview.write("📁 This object is folder!")

    def format_date(self, path):
        try:
            return datetime.fromtimestamp(os.stat(path).st_mtime).strftime("%d-%m-%Y | %H:%M")
        except Exception:
            return "Unknown"

    def update_files_dirs_table(self, path: str = "C:/"):
        table = self.query_one("#files-dirs-list", DataTable)
        self.current_dir = path

        try:
            items = self.get_dir_contents(path)
        except Exception as e:
            table.clear()
            self.notify(f"The path \"{path}\" does not exist!", severity="error", timeout=2)
            return

        table.clear()

        if isinstance(items, list):
            for item in items:
                date = self.format_date(item)
                size = self.format_size(os.stat(item).st_size)
                if item.is_dir():
                    file_type = "Folder"
                    name = Text(item.name, style="bold cyan")
                else:
                    file_type = "File"
                    name = Text(item.name, style="white")
                table.add_row(name, date, file_type, size)
        else:
            table.add_row(items, '', '', '')

    def get_dir_contents(self, dir):
        items = []
        folder = pathlib.Path(dir)
        try:
            for item in folder.iterdir():
                items.append(item)
        except PermissionError:
            return "There's no access to this folder"
        items.sort(key=lambda x: (not x.is_dir(), x.name.lower()))
        return items

    def read_file(self, file):
        preview = self.query_one("#preview", RichLog)
        preview.clear()

        file_path = pathlib.Path(file)
        if file_path.is_dir() or file_path.suffix.lower() in forbidden_extensions:
            preview.write("🚫 It's impossible to read this file")
            return

        try:
            with open(file, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read(10000)
                if len(content) >= 10000:
                    content += "\n... (cut)"
                preview.write(content)
        except Exception as e:
            preview.write(f"❌ Error: {e}")

    def get_file_info(self, file):
        info = os.stat(file)
        return info.st_mode, info.st_size, info.st_mtime


if __name__ == "__main__":
    file_manager = LuxurFM()
    greeting_animation()
    file_manager.run()
