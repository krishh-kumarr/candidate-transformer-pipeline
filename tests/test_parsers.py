"""
Tests for parser modules.
"""
from parsers import CSVParser, ATSParser, ResumeParser, NotesParser


def test_csv_parser(tmp_path):
    f = tmp_path / "test.csv"
    f.write_text("name,email,phone,current_company,title\nAlice,alice@example.com,1234567890,ACME,Dev\n", encoding="utf-8")
    parser = CSVParser()
    records = parser.parse(str(f))
    assert len(records) == 1
    assert records[0]["name"] == "Alice"
    assert records[0]["email"] == "alice@example.com"
    assert records[0]["experience"][0]["company"] == "ACME"


def test_ats_parser(tmp_path):
    f = tmp_path / "ats.json"
    f.write_text('{"candidateName": "Bob", "mail": "bob@example.com", "mobile": "+19998887777", "designation": "Lead", "organization": "Tech"}', encoding="utf-8")
    parser = ATSParser()
    records = parser.parse(str(f))
    assert len(records) == 1
    assert records[0]["name"] == "Bob"
    assert records[0]["email"] == "bob@example.com"


def test_resume_parser(tmp_path):
    f = tmp_path / "resume.txt"
    f.write_text("Charlie Brown\nchar@example.com\n+14155551212\nSKILLS\nPython, C++, Docker\n", encoding="utf-8")
    parser = ResumeParser()
    records = parser.parse(str(f))
    assert len(records) == 1
    assert records[0]["name"] == "Charlie Brown"
    assert records[0]["email"] == "char@example.com"
    assert "Python" in records[0]["skills"]


def test_notes_parser(tmp_path):
    f = tmp_path / "notes.txt"
    f.write_text("Candidate: Dave Smith\nContact: dave@example.com / 9876543210\nStrong in Kubernetes and React.", encoding="utf-8")
    parser = NotesParser()
    records = parser.parse(str(f))
    assert len(records) == 1
    assert records[0]["name"] == "Dave Smith"
    assert "Kubernetes" in records[0]["skills"]


def test_resume_parser_section_aware_and_malformed_discard(tmp_path):
    f = tmp_path / "section_resume.txt"
    content = """
    Eve Taylor
    eve@example.com | +1 800 555 0199
    
    EXPERIENCE
    Software Engineer - Google
    2022 - Present
    Built high performance ETL pipelines.
    
    PROJECTS
    AI Assistant App
    Jan 2021 - Dec 2021
    Designed user flows and backend architecture.
    
    EDUCATION
    Stanford University
    2021
    """
    f.write_text(content, encoding="utf-8")
    parser = ResumeParser()
    records = parser.parse(str(f))
    assert len(records) == 1
    # Check that project date/title didn't bleed into experience
    exp_companies = [e.get("company") for e in records[0]["experience"]]
    assert "Google" in exp_companies
    assert "AI Assistant App" not in exp_companies
    assert "Unknown Company" not in exp_companies

