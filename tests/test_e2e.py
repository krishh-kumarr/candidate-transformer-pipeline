"""
End-to-End pipeline integration test.
"""
import os
import json
from typer.testing import CliRunner
from main import app

runner = CliRunner()


def test_e2e_cli(tmp_path):
    output_file = tmp_path / "out.json"
    result = runner.invoke(app, [
        "--csv", "input/recruiter.csv",
        "--ats", "input/ats.json",
        "--resume", "input/resume.txt",
        "--notes", "input/notes.txt",
        "--config", "config/projection.json",
        "--output", str(output_file)
    ])

    assert result.exit_code == 0
    assert os.path.exists(str(output_file))
    with open(str(output_file), "r", encoding="utf-8") as f:
        data = json.load(f)

    assert "full_name" in data
    assert "primary_email" in data
    assert "skills" in data
    assert data["full_name"] == "Krish Kumar"


def test_e2e_explain(tmp_path):
    output_file = tmp_path / "out_explain.json"
    result = runner.invoke(app, [
        "--ats", "input/ats.json",
        "--resume", "input/resume.txt",
        "--explain",
        "--output", str(output_file)
    ])

    assert result.exit_code == 0
    assert "Reason: Normalized to E164" in result.stdout
    assert "Validation" in result.stdout
    assert "Pipeline metrics:" in result.stdout
