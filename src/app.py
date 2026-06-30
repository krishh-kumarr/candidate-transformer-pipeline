"""
Candidate Transformer Textual Application.
Interactive Terminal UI for Candidate Data Transformation.
"""
from textual.app import App
from src.screens.upload import UploadScreen


APP_CSS = """
Screen {
    background: #0d1117;
    color: #c9d1d9;
    align: center middle;
}

Header {
    background: #161b22;
    color: #f0f6fc;
    dock: top;
}

Footer {
    background: #161b22;
    color: #8b949e;
    dock: bottom;
}

#upload_container, #processing_container, #summary_container {
    padding: 1 2;
    width: 88;
    height: 1fr;
    margin: 1 2;
    overflow-y: auto;
}

#title, #proc_title, #sum_header {
    text-align: center;
    content-align: center middle;
    margin-bottom: 2;
    padding: 1;
    background: #161b22;
    border: round #30363d;
    color: #f0f6fc;
}

.file_section {
    height: auto;
    margin-bottom: 1;
    padding: 1 2;
    background: #161b22;
    border: round #30363d;
}

.section_label {
    text-style: bold;
    color: #8b949e;
    margin-bottom: 1;
}

.row {
    width: 100%;
    height: 3;
    margin: 0 0;
}

Input {
    width: 1fr;
    height: 3;
    margin-right: 1;
    background: #0d1117;
    border: solid #30363d;
}

Button {
    height: 3;
    min-width: 18;
    content-align: center middle;
    text-style: bold;
}

Button.-primary {
    background: #1f6feb;
    color: #ffffff;
    border: round #388bfd;
}

Button.-warning, Button.-success, Button.-default {
    background: #21262d;
    color: #f0f6fc;
    border: round #30363d;
}

.status_label {
    margin-top: 1;
    color: #3fb950;
}

#action_row, #summary_actions {
    margin-top: 2;
    align: center middle;
    height: auto;
}

#action_row Button, #summary_actions Button {
    margin: 0 1;
}

#progress_bar {
    margin: 2 0;
}

Collapsible {
    margin-top: 1;
    background: #161b22;
    border: solid #30363d;
}

.stats_box, .preview_box {
    margin: 1 0;
    padding: 1 2;
    background: #161b22;
    border: round #30363d;
}

#modal_container {
    width: 82;
    height: 34;
    margin: 2 4;
    background: #0d1117;
    border: round #58a6ff;
    padding: 1 2;
}

.modal_title {
    text-align: center;
    margin-bottom: 1;
    color: #f0f6fc;
}

#modal_scroll {
    height: 1fr;
    margin-bottom: 1;
    border: solid #30363d;
    padding: 1;
    background: #161b22;
}
"""


class CandidateTransformerApp(App):
    TITLE = "Candidate Data Transformer"
    SUB_TITLE = "Multi-Source Candidate Profile Pipeline"
    CSS = APP_CSS

    def on_mount(self) -> None:
        self.push_screen(UploadScreen())
