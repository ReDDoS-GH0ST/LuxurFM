import os
import time
import getpass
import platform
import subprocess
from textual.widget import Widget
from textual.containers import Horizontal
from textual.widgets import RichLog, Input, Static


def check_user():
    if platform.system() == "Windows":
        try:
            import ctypes
            is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
            return "administrator" if is_admin else "user"
        except:
            return "user"
    else:
        try:
            return "root" if os.getuid() == 0 else "user"
        except AttributeError:
            return "user"


class LuxurFMTerminal(Widget):
    def compose(self):
        with Horizontal(id="term-input-row"):
            yield Static(id="term-prompt")
            yield Input(id="term-input")
        yield RichLog(id="term-output", markup=True)

    def on_mount(self):
        self.term_prompt = self.query_one("#term-prompt", Static)
        self.term_input = self.query_one("#term-input", Input)
        self.term_output = self.query_one("#term-output", RichLog)

        self.cwd = os.getcwd()
        self.history = []
        self.history_index = 0

        self.update_prompt()

    def update_prompt(self):
        current_user = getpass.getuser()
        current_path = self.cwd

        if platform.system() == "Windows":
            try:
                import ctypes
                is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
                current_privileges = "administrator" if is_admin else "user"
            except:
                current_privileges = "user"
        else:
            try:
                current_privileges = "root" if os.getuid() == 0 else "user"
            except AttributeError:
                current_privileges = "user"

        symbol = "[bold red]#[/bold red]" if current_privileges in ("root",
                                                                    "administrator") else "[bold green]$[/bold green]"

        prompt = f"[bold cyan]*──([/bold cyan][bold red]{current_privileges}[/bold red][bold white]㉿[/bold white][bold red]{current_user}[/bold red][bold cyan])──([/bold cyan][bold green]{current_path}[/bold green][bold cyan])──[/bold cyan]{symbol} "

        self.term_prompt.update(prompt)

    def run_command(self, command):
        try:
            result = subprocess.run(
                command,
                shell=True,
                text=True,
                capture_output=True,
                encoding="utf-8",
                errors="replace",
                cwd=self.cwd
            )

            time.sleep(0.05)

            if result.stdout:
                self.term_output.write(result.stdout.rstrip())
            if result.stderr:
                self.term_output.write(f"[bold red]{result.stderr.rstrip()}[/bold red]")
            if result.returncode != 0 and not result.stdout and not result.stderr:
                self.term_output.write(f"[yellow]Command finished with the exit code {result.returncode}[/yellow]")

        except FileNotFoundError:
            self.term_output.write("[red]Error: command is unknown![/red]")
        except Exception as e:
            self.term_output.write(f"[red]Error: {e}[/red]")

    def change_directory(self, new_path):
        try:
            if os.path.isabs(new_path):
                target = new_path
            else:
                target = os.path.join(self.cwd, new_path)

            target = os.path.normpath(target)

            if os.path.isdir(target):
                self.cwd = target
                self.update_prompt()

                if hasattr(self.app, "update_files_dirs_table"):
                    self.app.update_files_dirs_table(target)
                    self.app.current_dir = target
                    self.app.query_one("#path-input", Input).value = target
            else:
                self.term_output.write(f"[red]Error: \"{new_path}\" is not folder![/red]")
        except Exception as e:
            self.term_output.write(f"[red]Error: {e}[/red]")

    def close_terminal(self):
        if hasattr(self.app, 'toggle_terminal'):
            self.app.toggle_terminal()

    def on_input_submitted(self, event: Input.Submitted):
        event.stop()
        command = event.value.strip()
        if not command:
            return

        self.term_input.value = ''

        self.history.append(command)
        self.history_index = len(self.history)

        self.term_output.write(f"[bold cyan]❯ {command}[/bold cyan]")

        if command.lower() in ("exit", "quit"):
            self.close_terminal()
            return
        elif command.lower() == "clear":
            self.term_output.clear()
            return
        elif command.lower() == "help":
            if hasattr(self.app, "toggle_doc"):
                self.app.toggle_doc()
            return
        elif command.lower() == "cd":
            self.cwd = os.path.expanduser("~")
            self.update_prompt()
            if hasattr(self.app, "update_files_dirs_table"):
                self.app.update_files_dirs_table(self.cwd)
            return
        elif command.startswith("cd "):
            self.change_directory(command[3:].strip())
            return
        elif command.lower() == "pwd":
            self.term_output.write(f"[green]{self.cwd}[/green]")
            return

        self.run_command(command)

    def on_key(self, event):
        if event.key == "up":
            event.stop()
            if self.history_index > 0:
                self.history_index -= 1
                self.term_input.value = self.history[self.history_index]
            return

        elif event.key == "down":
            event.stop()
            if self.history_index < len(self.history) - 1:
                self.history_index += 1
                self.term_input.value = self.history[self.history_index]
            else:
                self.history_index = len(self.history)
                self.term_input.value = ''
            return

        elif event.key == "ctrl+t":
            event.stop()
            if hasattr(self.app, 'toggle_terminal'):
                self.app.toggle_terminal()
            return
