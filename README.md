# Candidate Data Transformer

An ultra-fast (<15ms), 100% deterministic ETL pipeline and interactive Terminal UI that transforms noisy, multi-source candidate records (unstructured resumes in PDF/DOCX/TXT, structured ATS JSON exports, HR spreadsheets, and recruiter notes) into unified, high-confidence, schema-valid canonical JSON profiles.

---

## 🏗 Directory Structure

```text
candidate-transformer/
├── config/                # Runtime projection & schema validation configurations
├── input/                 # Sample heterogeneous input files (PDF, JSON, CSV, TXT)
├── merger/                # Conflict resolution, deduplication & confidence engine
├── models/                # Pydantic data models & schema definitions
├── normalizers/           # Deterministic normalizers (E.164 phone, ISO date, skills)
├── output/                # Emitted canonical and custom projected JSON profiles
├── parsers/               # Multi-format ingestion parsers with section boundary detection
├── projector/             # Dynamic runtime output projection & masking engine
├── src/                   # Interactive Textual Terminal UI (--ui mode)
├── tests/                 # Automated pytest unit & end-to-end test suite
├── utils/                 # Logging & filesystem utilities
├── validators/            # Pre-emission schema validation engine
├── TECHNICAL_DESIGN.md    # Single-page architectural technical design document
├── main.py                # CLI entry point with auto-exec environment wrapper
└── requirements.txt       # Python dependencies
```

---

## 🚀 How to Run

### 1. Installation & Virtual Environment Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Launch Interactive Terminal UI
Run the interactive dashboard featuring real-time Explain Mode, audit reports, and decision logs:
```bash
python3 main.py --ui
```

### 3. Run Pipeline via Command Line
Execute the transformation pipeline directly from the terminal specifying source files and output destinations:
```bash
python3 main.py \
  --resume input/resume.txt \
  --ats input/ats.json \
  --config config/default.json \
  --output output/output.json
```

### 4. Run Automated Test Suite
Execute the unit and end-to-end verification test suite:
```bash
pytest
```
