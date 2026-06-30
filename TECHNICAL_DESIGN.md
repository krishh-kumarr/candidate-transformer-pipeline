# Candidate Data Transformer — Technical Design One-Pager

## Problem Framing & Executive Summary
Enterprise hiring ecosystems suffer from severe data fragmentation. Candidate profiles arrive across heterogeneous channels: unstructured digital resumes (PDF/DOCX/TXT), structured ATS exports (JSON), HR screening spreadsheets (CSV), and informal recruiter notes. These sources contain conflicting titles, duplicate records, non-standard phone numbers, unnormalized dates, and section-bleeding text.

Our solution is an ultra-fast (<15ms), 100% deterministic, offline ETL pipeline and interactive Terminal UI. It transforms noisy multi-source candidate data into a unified, high-confidence, schema-valid canonical JSON profile.

---

## 1. End-to-End Pipeline Breakdown
The architecture executes an 8-stage sequential pipeline:

```mermaid
flowchart LR
    A[Detect & Ingest] --> B[Extract & Tag]
    B --> C[Normalize]
    C --> D[Merge & Dedup]
    D --> E[Conflict Resolution]
    E --> F[Derived Metrics]
    F --> G[Dynamic Projection]
    G --> H[Validate & Audit]
```

1. **Detect & Ingest**: Autodetects input file types (PDF, JSON, CSV, TXT). Uses section-aware regex segmentation on unstructured resumes to establish strict boundaries (Profile, Experience, Education, Projects), preventing cross-section bleeding.
2. **Extract & Tag Provenance**: Parses raw entities from each source independently. Every extracted field is tagged with granular metadata: source origin, extraction method, and baseline confidence score.
3. **Standardized Normalization**: Converts heterogeneous raw strings into strict global standards across all data types (phones, dates, locations, skills).
4. **Merge & Deduplication**: Identifies candidate identity across records and performs multi-value deduplication using exact and fuzzy matching heuristics.
5. **Conflict Resolution & Confidence Scoring**: Resolves discrepancies between sources using deterministic authority weighting. Computes a weighted overall candidate confidence score.
6. **Derived Metrics Calculation**: Calculates aggregate professional metrics (e.g., total years of experience) strictly from validated chronological work history.
7. **Dynamic Projection**: Adapts the canonical profile at runtime based on external configuration, stripping internal metadata or filtering fields to match consumer specifications.
8. **Validate & Audit**: Runs strict JSON Schema validation against the projected output and generates detailed Explain Mode audit trails and Decision Logs.

---

## 2. Canonical Output Schema & Normalized Formats
The canonical candidate model defines a clean, extensible structure:
- `candidate_id`: Unique string identifier (from ATS or UUID fallback).
- `full_name`: Standardized title-cased full string.
- `emails`: Deduplicated list of lowercase email strings.
- `phones`: Deduplicated list of E.164 formatted phone strings.
- `location`: Object containing normalized `{ city, region, country }`.
- `links`: Object containing `{ linkedin, github, portfolio, other }`.
- `headline`: Standardized professional headline string.
- `years_experience`: Float representing total professional work experience.
- `skills`: Alphabetically sorted list of objects `{ name, confidence, sources }`.
- `experience`: Chronologically sorted list (most recent first) of validated professional roles `{ company, title, start, end, summary }`.
- `education`: List of academic credentials `{ institution, degree, field, end_year }`.
- `overall_confidence`: Normalized float `[0.55 - 0.97]` reflecting profile quality.

### Normalized Standards Chosen
- **Phone Numbers**: ITU-T E.164 international standard (e.g., `+919876543210`). Strips trunk prefixes, spaces, and punctuation; infers default country code (`+91`/`+1`) when missing.
- **Dates**: ISO 8601 year-month (`YYYY-MM`) or year (`YYYY`). Ambiguous terms ("Present", "Current", "Now") and empty strings normalize directly to native `null`.
- **Locations**: ISO 3166-1 alpha-2 country codes (`IN`, `US`) with standardized city/state capitalization.
- **Skills**: Lowercase canonical dictionary mapping (e.g., `reactjs` -> `React`, `k8s` -> `Kubernetes`). Output arrays are explicitly sorted alphabetically for deterministic diffing.
- **URLs**: Protocol standardization (`https://`), lowercase hostnames, stripped trailing slashes.

---

## 3. Merge / Conflict-Resolution Policy & Confidence Scoring

### Match Keys & Deduplication
- **Candidate Identity**: Exact match on candidate ID or normalized email address.
- **Multi-Value Arrays (Emails / Phones)**: Exact match set-union on normalized strings.
- **Skills**: Case-insensitive dictionary match. Provenance lists aggregate all contributing sources.
- **Work Experience**: Semantic composite match on `(company_name, job_title)`. Uses substring containment and fuzzy overlap tolerance (>3 chars) to merge redundant entries from ATS and resume.
- **Education**: Token set intersection filtering out generic academic words ("University", "College", "Institute").

### Conflict Resolution (Picking a Winner)
- **Single-Value Fields (Name, Headline)**: Highest confidence source wins. For example, structured ATS exports (base confidence `0.95`) override raw resume extractions (base confidence `0.90`) on conflicting headlines.
- **Field Swapping Recovery**: If an ATS record swaps company and title (e.g., `company="iOS Developer Intern"`, `title="Infosys"`), the merger detects role keywords ("intern", "engineer", "developer", "manager") and automatically reverses them.
- **Multi-Value Union**: Attributes found in any source are merged. If one source provides richer text (e.g., a detailed summary or exact start/end dates), it enriches the base entry rather than duplicating.

### Confidence Assignment
- **Base Source Authority**: ATS Export = `0.95` | Resume PDF/TXT = `0.90` | HR CSV = `0.85` | Manual Notes = `0.75`.
- **Field-Level Provenance**: Each attribute tracks its winning source, extraction method, and field confidence.
- **Overall Profile Confidence**: Computed as the average of all field confidence scores minus a penalty (`0.08` per missing core field such as name, email, or experience), clamped strictly between `0.55` and `0.97`.

---

## 4. Runtime Custom-Output Configuration (Projection + Validation)

### Dynamic Projection Engine
Controlled via external runtime configuration (`config/projection.json`):
- **Feature Toggles**: `include_confidence` and `include_provenance` booleans control whether internal metadata blocks (`_confidence`, `_provenance`) are injected or stripped.
- **Field Filtering**: Supports dynamic allowlists/blocklists to tailor JSON payloads for specific downstream consumers (e.g., redacting contact info for blind screening).
- **Automated Output Polish**: Recursively post-processes final payloads to convert empty strings (`""`) into native `null` and strip empty data containers (such as `"other": []` inside links).

### Strict Schema Validation
- Evaluates the projected dictionary against a strict JSON Schema (`config/schema.json`).
- Verifies required keys, regex patterns for E.164 phones and email addresses, and correct data types.
- Emits a structured audit report detailing validation status (`Passed` / `Failed`), error counts, and zero-tolerance formatting checks.

---

## 5. Edge Cases Handled & Deliberate Time-Pressure Trade-Offs

### Handled Edge Cases (3–5)
1. **Cross-Section Resume Bleeding**: Without strict bounds, applicant profile statements or club activities leak into experience summaries. Handled via section-aware regex boundary anchoring (`EXPERIENCE`, `EDUCATION`, `PROJECTS`).
2. **Non-Professional Work History Overlap**: Resumes often list student clubs, campus societies (`IEEE Club`), or ongoing training under work experience. Handled by filtering out non-professional extracurricular keywords before computing `years_experience`, preventing inflated career duration (e.g., correcting `6.1` years down to actual `1.4` years).
3. **ATS Field Swapping & Malformed Records**: HR data entry errors frequently swap company names and job titles. Handled via keyword detection heuristics that correct swapped roles and discard incomplete records lacking both entity name and title.
4. **Country-Code-Less Phone Numbers**: Local resumes often write 10-digit numbers (`9876543210`) or trunk prefixes (`09876543210`). Handled by stripping trunk digits and inferring regional E.164 country codes based on location context.
5. **Chronological Ordering of Ongoing Roles**: Handled by sorting experience entries most recent first, evaluating `null` / "Present" end dates as current year/month.

### What Was Deliberately Left Out Under Time Pressure
- **OCR / Vision Models for Scanned Image Resumes**: Relying strictly on digital text layer extraction (`pdfplumber` / `pypdf`) rather than integrating Tesseract or multimodal LLMs, ensuring sub-15ms execution without GPU overhead.
- **LLM / Embedding-Based Semantic Matching**: Avoiding vector databases or external OpenAI API calls for role merging. Deterministic substring and keyword intersection provides 100% reproducibility and zero network latency.
- **External REST API Geocoding**: Local lookup tables standardize major cities and country codes without querying Google Maps or OpenStreetMap APIs, guaranteeing complete offline reliability.
