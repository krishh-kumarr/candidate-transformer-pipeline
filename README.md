# Candidate Data Transformer ETL Pipeline

An enterprise-grade, deterministic, explainable, and resilient **Candidate Data Transformer** that ingests candidate data from heterogeneous structured and unstructured sources, normalizes fields, resolves conflicting information via confidence scoring, tracks full provenance, and dynamically projects output using runtime configuration.

```
Messy Sources ──► Parsing Layer ──► Normalization Layer ──► Merge Engine ──► Projection Engine ──► Canonical JSON
```

---

## 🌟 Key Features

1. **Multi-Source Ingestion (Zero Crash Guarantee)**
   - **Structured**: Recruiter CSVs, ATS JSON Exports.
   - **Unstructured**: Resumes (PDF, DOCX, TXT), Free-form Recruiter Notes (.txt).
   - *Resilience*: Missing or malformed records are safely captured as `null` or partial records without terminating pipeline execution.

2. **Standardized Normalization Layer**
   - **Phones**: Converts messy phone formats (`9876543210`, `+91-9876543210`, `(415) 555-1212`) into standard **E.164** format (`+919876543210`).
   - **Dates**: Normalizes heterogeneous date strings (`Jan 2023`, `01/2023`, `2023-01`) into standard `YYYY-MM` format.
   - **Skills**: Canonicalizes skill aliases (`Cpp` -> `C++`, `JS` -> `JavaScript`, `ML` -> `Machine Learning`) with exact map lookups and fuzzy matching (`RapidFuzz`).
   - **Emails**: Lowercases, strips whitespace, and removes duplicates.

3. **Deterministic Conflict Resolution & Provenance Tracking**
   - **Confidence Hierarchy**:
     - `ATS JSON`: `1.00`
     - `Recruiter CSV`: `0.95`
     - `Resume`: `0.90`
     - `LinkedIn / GitHub`: `0.85`
     - `Recruiter Notes`: `0.60`
   - For single-value fields (`full_name`, `headline`), highest confidence wins.
   - Multi-value arrays (`emails`, `phones`, `skills`) are unioned and deduplicated while aggregating source metadata.
   - Full provenance metadata is tracked for every attribute.

4. **Runtime Configurable Output Projection**
   - No code changes needed! Modifying `config/projection.json` dynamically selects, renames, normalizes, or alters missing-value behaviors (`null`, `omit`, `error`) at runtime.

5. **Strict Schema Validation**
   - Uses `Pydantic` and custom schema validators to ensure emitted JSON adheres strictly to required data types and structural integrity.

---

## 🏗 Architecture & Folder Structure

```text
candidate-transformer/
├── input/                 # Sample heterogeneous input files
│   ├── recruiter.csv
│   ├── ats.json
│   ├── resume.txt
│   └── notes.txt
├── output/                # Generated canonical and custom projected JSON profiles
│   ├── candidate.json
│   └── custom_output.json
├── config/                # Runtime projection configuration files
│   ├── default.json
│   └── projection.json
├── parsers/               # Source-specific ingestion parsers
│   ├── base.py
│   ├── csv_parser.py
│   ├── ats_parser.py
│   ├── resume_parser.py
│   └── notes_parser.py
├── normalizers/           # Field normalizers (phone, date, skill, email)
│   ├── phone.py
│   ├── date.py
│   ├── skills.py
│   └── email.py
├── merger/                # Conflict resolution, confidence & provenance tracking
│   ├── confidence.py
│   ├── provenance.py
│   └── merge.py
├── models/                # Pydantic data and configuration schemas
│   ├── schema.py
│   └── config_schema.py
├── projector/             # Dynamic runtime JSON projection engine
│   └── projection.py
├── validators/            # Pre-emission schema validators
│   └── validate.py
├── utils/                 # Logging and file helpers
├── tests/                 # Automated pytest test suite
├── main.py                # Typer CLI application
└── requirements.txt       # Python dependencies
```

---

## 🚀 Installation & Setup

### Requirements
- Python 3.11+

### Step 1: Create and Activate Virtual Environment
```bash
cd candidate-transformer
python3 -m venv .venv
source .venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 💻 Usage & CLI Commands

Run the pipeline using the Typer CLI:

### 1. Run with Custom Runtime Configuration
```bash
python main.py \
  --csv input/recruiter.csv \
  --ats input/ats.json \
  --resume input/resume.txt \
  --notes input/notes.txt \
  --config config/projection.json \
  --output output/custom_output.json \
  --verbose
```

### 2. Run with Default Full Canonical Schema
```bash
python main.py \
  --csv input/recruiter.csv \
  --ats input/ats.json \
  --resume input/resume.txt \
  --notes input/notes.txt \
  --config config/default.json \
  --output output/candidate.json
```

---

## 🧪 Testing

Execute the comprehensive automated test suite covering normalizers, parsers, conflict resolution, runtime projection, and CLI execution:

```bash
pytest -v tests/
```

All 5 test suites pass with 100% success rate.
