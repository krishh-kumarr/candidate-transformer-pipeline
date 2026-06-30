"""
Upload screen for selecting files natively via macOS Finder or input field.
"""
import os
import subprocess
# pyrefly: ignore [missing-import]
from textual.app import ComposeResult
# pyrefly: ignore [missing-import]
from textual.screen import Screen
# pyrefly: ignore [missing-import]
from textual.containers import Vertical, Horizontal, ScrollableContainer
# pyrefly: ignore [missing-import]
from textual.widgets import Header, Footer, Static, Button, Input, Label


class UploadScreen(Screen):
    BINDINGS = [("q", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with ScrollableContainer(id="upload_container"):
            yield Static("[bold white]Candidate Data Transformer[/bold white]\n[dim]Multi-Source Candidate Profile Pipeline[/dim]", id="title")
            
            with Vertical(classes="file_section"):
                yield Label("Resume PDF / DOCX / TXT:", classes="section_label")
                with Horizontal(classes="row"):
                    yield Input(placeholder="Drop or paste resume file path here...", id="resume_input")
                    yield Button("Select Resume", id="btn_select_resume", variant="default")
                yield Label("[ Not Selected ]", id="resume_status", classes="status_label")

            with Vertical(classes="file_section"):
                yield Label("ATS JSON Export:", classes="section_label")
                with Horizontal(classes="row"):
                    yield Input(placeholder="Drop or paste ATS JSON file path here...", id="ats_input")
                    yield Button("Select ATS JSON", id="btn_select_ats", variant="default")
                yield Label("[ Not Selected ]", id="ats_status", classes="status_label")

            with Vertical(classes="file_section"):
                yield Label("Recruiter CSV Export:", classes="section_label")
                with Horizontal(classes="row"):
                    yield Input(placeholder="Drop or paste Recruiter CSV file path here...", id="csv_input")
                    yield Button("Select CSV", id="btn_select_csv", variant="default")
                yield Label("[ Not Selected ]", id="csv_status", classes="status_label")

            with Vertical(classes="file_section"):
                yield Label("Recruiter Notes TXT:", classes="section_label")
                with Horizontal(classes="row"):
                    yield Input(placeholder="Drop or paste Notes TXT file path here...", id="notes_input")
                    yield Button("Select Notes", id="btn_select_notes", variant="default")
                yield Label("[ Not Selected ]", id="notes_status", classes="status_label")

            with Vertical(classes="file_section"):
                yield Label("Runtime Projection Config (Optional):", classes="section_label")
                with Horizontal(classes="row"):
                    yield Input(placeholder="config/default.json", id="config_input")
                    yield Button("Select Config", id="btn_select_config", variant="default")
                yield Label("[ Default ]", id="config_status", classes="status_label")

            with Horizontal(id="action_row"):
                yield Button("Transform", id="btn_transform", variant="primary")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_select_resume":
            path = self._open_macos_dialog("Select Resume File")
            if path:
                self.query_one("#resume_input", Input).value = path
                self.query_one("#resume_status", Label).update(f"[bold green]Selected:[/bold green] {os.path.basename(path)}")
        elif event.button.id == "btn_select_ats":
            path = self._open_macos_dialog("Select ATS JSON File")
            if path:
                self.query_one("#ats_input", Input).value = path
                self.query_one("#ats_status", Label).update(f"[bold green]Selected:[/bold green] {os.path.basename(path)}")
        elif event.button.id == "btn_select_csv":
            path = self._open_macos_dialog("Select Recruiter CSV File")
            if path:
                self.query_one("#csv_input", Input).value = path
                self.query_one("#csv_status", Label).update(f"[bold green]Selected:[/bold green] {os.path.basename(path)}")
        elif event.button.id == "btn_select_notes":
            path = self._open_macos_dialog("Select Recruiter Notes TXT File")
            if path:
                self.query_one("#notes_input", Input).value = path
                self.query_one("#notes_status", Label).update(f"[bold green]Selected:[/bold green] {os.path.basename(path)}")
        elif event.button.id == "btn_select_config":
            path = self._open_macos_dialog("Select Projection Config JSON")
            if path:
                self.query_one("#config_input", Input).value = path
                self.query_one("#config_status", Label).update(f"[bold green]Selected:[/bold green] {os.path.basename(path)}")
        elif event.button.id == "btn_transform":
            resume_path = self.query_one("#resume_input", Input).value.strip()
            ats_path = self.query_one("#ats_input", Input).value.strip()
            csv_path = self.query_one("#csv_input", Input).value.strip()
            notes_path = self.query_one("#notes_input", Input).value.strip()
            config_path = self.query_one("#config_input", Input).value.strip()

            if not resume_path and not ats_path and not csv_path and not notes_path:
                self.notify("Please select at least one input file (Resume, ATS, CSV, or Notes)!", severity="error")
                return

            from src.screens.processing import ProcessingScreen
            self.app.push_screen(ProcessingScreen(resume_path, ats_path, csv_path, notes_path, config_path))

    def on_input_changed(self, event: Input.Changed) -> None:
        path = event.value.strip()
        if event.input.id == "resume_input":
            if os.path.exists(path):
                self.query_one("#resume_status", Label).update(f"[bold green]✔ Ready:[/bold green] {os.path.basename(path)}")
            else:
                self.query_one("#resume_status", Label).update("[ Not Selected ]" if not path else "[red]File not found[/red]")
        elif event.input.id == "ats_input":
            if os.path.exists(path):
                self.query_one("#ats_status", Label).update(f"[bold green]✔ Ready:[/bold green] {os.path.basename(path)}")
            else:
                self.query_one("#ats_status", Label).update("[ Not Selected ]" if not path else "[red]File not found[/red]")
        elif event.input.id == "csv_input":
            if os.path.exists(path):
                self.query_one("#csv_status", Label).update(f"[bold green]✔ Ready:[/bold green] {os.path.basename(path)}")
            else:
                self.query_one("#csv_status", Label).update("[ Not Selected ]" if not path else "[red]File not found[/red]")
        elif event.input.id == "notes_input":
            if os.path.exists(path):
                self.query_one("#notes_status", Label).update(f"[bold green]✔ Ready:[/bold green] {os.path.basename(path)}")
            else:
                self.query_one("#notes_status", Label).update("[ Not Selected ]" if not path else "[red]File not found[/red]")
        elif event.input.id == "config_input":
            if os.path.exists(path):
                self.query_one("#config_status", Label).update(f"[bold green]✔ Ready:[/bold green] {os.path.basename(path)}")
            else:
                self.query_one("#config_status", Label).update("[ Default ]" if not path else "[red]File not found[/red]")

    def _open_macos_dialog(self, prompt: str) -> str:
        try:
            script = f'''
            tell application "System Events"
                activate
                set chosenFile to choose file with prompt "{prompt}"
            end tell
            return POSIX path of chosenFile
            '''
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        return ""
