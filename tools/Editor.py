import os
import sys
import pathlib
from datetime import datetime
from textual.widgets import *
from textual.widget import Widget
from textual.containers import Horizontal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.base import extensions


class LuxurFMEditor(Widget):
    def compose(self):
        with Horizontal(id="editor-header"):
            yield Static(datetime.now().strftime("%d-%m-%Y | %H:%M"), id="editor-date")
            yield Static("File: [No name]", id="file-name")
        yield TextArea(id="main-text-area")

    def on_mount(self):
        self.is_saved = True
        self.file_path = None

    def save_changes(self, file):
        text = self.query_one("#main-text-area", TextArea).text
        try:
            with open(file, "w", encoding="utf-8") as f:
                f.write(text)
            self.is_saved = True
            self.notify(f"File {file} is saved", severity="information")
        except Exception as e:
            self.notify(f"Error: {e}")

    def define_file(self, file):
        suffix = pathlib.Path(file).suffix
        return extensions.get(suffix, None)

    def define_editor_highlighting(self, file):
        language = self.define_file(file)
        if not language:
            return None
        textarea = self.query_one("#main-text-area", TextArea)
        textarea.language = language

    def on_key(self, event):
        if event.key == "ctrl+s":
            if self.file_path:
                self.save_changes(self.file_path)
            else:
                self.app.ask_save()
            event.stop()

    def open_file(self, path):
        try:
            with open(pathlib.Path(path), "r", encoding="utf-8") as file:
                file_content = file.read()
            self.query_one("#main-text-area", TextArea).text = file_content
            self.query_one("#file-name", Static).update(f"File: {path}")
            self.file_path = path
            self.is_saved = True
            self.define_editor_highlighting(path)
        except Exception as e:
            self.notify(f"Error: {e}")

    def new_file(self):
        try:
            self.query_one("#file-name", Static).update("File: [No name]")
            self.query_one("#main-text-area", TextArea).text = ""
            self.file_path = None
            self.is_saved = True
        except Exception as e:
            self.notify(f"Error: {e}")
