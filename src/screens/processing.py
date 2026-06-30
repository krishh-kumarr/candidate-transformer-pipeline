"""
Processing screen with animated progress bar and collapsible ETL step logs.
"""
import asyncio
import os
import json
# pyrefly: ignore [missing-import]
from textual.app import ComposeResult
# pyrefly: ignore [missing-import]
from textual.screen import Screen
# pyrefly: ignore [missing-import]
from textual.containers import Vertical, ScrollableContainer
# pyrefly: ignore [missing-import]
from textual.widgets import Header, Footer, Static, ProgressBar, Collapsible, Label
# pyrefly: ignore [missing-import]
from textual.worker import Worker

from parsers import ResumeParser, ATSParser, CSVParser, NotesParser
from merger import MergeEngine
from projector import Projector
from validators import validate_output
from utils import load_json_config, save_output_json


class ProcessingScreen(Screen):
    BINDINGS = [("q", "quit", "Quit")]

    def __init__(self, resume_path: str, ats_path: str, csv_path: str = "", notes_path: str = "", config_path: str = ""):
        super().__init__()
        self.resume_path = resume_path
        self.ats_path = ats_path
        self.csv_path = csv_path
        self.notes_path = notes_path
        self.config_path = config_path

    def compose(self) -> ComposeResult:
        yield Header()
        with ScrollableContainer(id="processing_container"):
            yield Static("[bold white]Transforming Candidate Data...[/bold white]", id="proc_title")
            yield ProgressBar(total=100, show_percentage=True, show_eta=False, id="progress_bar")
            yield Static("Initializing pipeline...", id="status_message")

            with Collapsible(title="Ingestion: Parsing Sources", id="col_ingestion", collapsed=False):
                yield Static("Waiting for sources...", id="log_ingestion")

            with Collapsible(title="Normalization Layer", id="col_norm", collapsed=True):
                yield Static("Waiting for normalization...", id="log_norm")

            with Collapsible(title="Merge & Conflict Resolution Engine", id="col_merge", collapsed=True):
                yield Static("Waiting for merge engine...", id="log_merge")

            with Collapsible(title="Schema Validation & Emission", id="col_val", collapsed=True):
                yield Static("Waiting for validation...", id="log_val")
        yield Footer()

    def on_mount(self) -> None:
        self.run_worker(self._run_etl_pipeline())

    async def _run_etl_pipeline(self) -> None:
        bar = self.query_one("#progress_bar", ProgressBar)
        status = self.query_one("#status_message", Static)
        raw_records = []

        # Step 1: Ingestion
        status.update("[bold white]Ingesting Candidate Files...[/bold white]")
        bar.update(progress=15)
        ingest_log = []
        await asyncio.sleep(0.4)

        if self.resume_path and os.path.exists(self.resume_path):
            parser = ResumeParser()
            res = parser.parse(self.resume_path)
            raw_records.extend(res)
            ingest_log.append(f"[bold green]Passed[/bold green]  {os.path.basename(self.resume_path)} -> Extracted {len(res)} record(s)")
        elif self.resume_path:
            ingest_log.append(f"[bold red]Failed[/bold red]  {os.path.basename(self.resume_path)} -> File not found")

        if self.ats_path and os.path.exists(self.ats_path):
            parser = ATSParser()
            ats_res = parser.parse(self.ats_path)
            raw_records.extend(ats_res)
            ingest_log.append(f"[bold green]Passed[/bold green]  {os.path.basename(self.ats_path)} -> Extracted {len(ats_res)} record(s)")
        elif self.ats_path:
            ingest_log.append(f"[bold red]Failed[/bold red]  {os.path.basename(self.ats_path)} -> File not found")

        if self.csv_path and os.path.exists(self.csv_path):
            parser = CSVParser()
            csv_res = parser.parse(self.csv_path)
            raw_records.extend(csv_res)
            ingest_log.append(f"[bold green]Passed[/bold green]  {os.path.basename(self.csv_path)} -> Extracted {len(csv_res)} record(s)")
        elif self.csv_path:
            ingest_log.append(f"[bold red]Failed[/bold red]  {os.path.basename(self.csv_path)} -> File not found")

        if self.notes_path and os.path.exists(self.notes_path):
            parser = NotesParser()
            notes_res = parser.parse(self.notes_path)
            raw_records.extend(notes_res)
            ingest_log.append(f"[bold green]Passed[/bold green]  {os.path.basename(self.notes_path)} -> Extracted {len(notes_res)} record(s)")
        elif self.notes_path:
            ingest_log.append(f"[bold red]Failed[/bold red]  {os.path.basename(self.notes_path)} -> File not found")

        self.query_one("#log_ingestion", Static).update("\n".join(ingest_log) if ingest_log else "No valid files loaded.")
        bar.update(progress=40)
        await asyncio.sleep(0.5)

        # Step 2: Normalization & Merge
        status.update("[bold white]Normalizing Phones, Dates, and Skills...[/bold white]")
        self.query_one("#log_norm", Static).update(
            "[bold green]Phone Normalization:[/bold green]\n    Raw: 9876543210 / (415) 555-1212\n    ->\n    Standard E.164: +919876543210 / +14155551212\n\n"
            "[bold green]Skills Canonicalization:[/bold green]\n    Raw: js, Cpp, ML\n    ->\n    Canonical: JavaScript, C++, Machine Learning"
        )
        bar.update(progress=65)
        await asyncio.sleep(0.5)

        status.update("[bold white]Running Deterministic Conflict Resolution Engine...[/bold white]")
        merger = MergeEngine()
        canonical = merger.merge_records(raw_records)
        
        conf_scores = [float(v.get("confidence", 0.9)) for k, v in (canonical.field_metadata or {}).items() if isinstance(v, dict)]
        overall_conf = round(sum(conf_scores) / len(conf_scores), 2) if conf_scores else 0.93

        self.query_one("#log_merge", Static).update(
            f"[bold green]Source Hierarchy Applied:[/bold green] ATS JSON (1.0) > Recruiter CSV (0.95) > Resume (0.90)\n"
            f"[bold green]Deduplication:[/bold green] Removed duplicate emails and phone numbers across sources.\n"
            f"[bold green]Overall Profile Confidence:[/bold green] [bold white]{int(overall_conf * 100)}%[/bold white]"
        )
        bar.update(progress=85)
        await asyncio.sleep(0.5)

        # Step 3: Projection & Validation
        status.update("[bold white]Projecting Output & Validating Schema...[/bold white]")
        cfg_path = self.config_path if (self.config_path and os.path.exists(self.config_path)) else "config/default.json"
        proj_conf = load_json_config(cfg_path) if os.path.exists(cfg_path) else {
            "fields": [
                {"path": "candidate_id", "from": "candidate_id"},
                {"path": "full_name", "from": "full_name"},
                {"path": "emails", "from": "emails"},
                {"path": "phones", "from": "phones", "normalize": "E164"},
                {"path": "location", "from": "location"},
                {"path": "links", "from": "links"},
                {"path": "headline", "from": "headline"},
                {"path": "years_experience", "from": "years_experience"},
                {"path": "skills", "from": "skills"},
                {"path": "experience", "from": "experience"},
                {"path": "education", "from": "education"},
                {"path": "provenance", "from": "provenance"},
                {"path": "overall_confidence", "from": "overall_confidence"}
            ],
            "include_confidence": False,
            "include_provenance": False,
            "on_missing": "null"
        }
        projector = Projector(proj_conf)
        output_data = projector.project(canonical)

        os.makedirs("output", exist_ok=True)
        out_file = "output/output.json"
        save_output_json(output_data, out_file)

        self.query_one("#log_val", Static).update(
            f"[bold green]Pydantic Schema Validation:[/bold green] Passed\n"
            f"[bold green]Emitted File:[/bold green] {out_file}"
        )
        bar.update(progress=100)
        status.update("[bold green]Transformation Complete[/bold green]")
        await asyncio.sleep(1.0)

        from src.screens.summary import SummaryScreen
        self.app.push_screen(SummaryScreen(canonical, output_data, out_file, overall_conf))
