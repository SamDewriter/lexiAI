# LexiAI — Legal Document Data Pipeline

A data engineering pipeline for a Nigerian AI-powered legal retrieval system. The pipeline ingests raw document data, validates it, cleans it, and loads it into PostgreSQL for analytics and model training.

---

## Project Overview

LexiAI ingests legal documents uploaded by law firms, extracts text chunks for vector search, and logs user queries and retrieval results. This repository contains the data pipeline that feeds the system.

## Architecture

```
generate_data.py → raw_data/ → ingest.py → validate.py → transform.py → load.py → PostgreSQL
```

## File Structure

```
lexiAI/
├── scripts/
│   ├── generate_data.py   # Data seeding script
│   ├── ingest.py          # Reads raw CSVs into DataFrames
│   ├── validate.py        # Pre-clean data quality checks
│   ├── transform.py       # Cleaning and normalisation functions
│   ├── load.py            # Loads cleaned DataFrames to PostgreSQL
│   └── pipeline.py        # Orchestrates the full pipeline
├── sql/
│   ├── schema.sql         # Table definitions
│   └── analytics.sql      # Example analytical queries
├── raw_data/              # Raw CSV exports (not committed)
└── requirements.txt
```

## Tables

| Table | Rows (approx.) | Description |
|---|---|---|
| `legal_documents` | ~102,000 raw | Documents uploaded by law firms |
| `extracted_chunks` | ~700,000 raw | Text chunks extracted per document |
| `retrieval_logs` | 50,000 | User queries and retrieval feedback |
| `training_dataset` | Cleaned join | Documents + chunks merged for model training |

---

## Setup

### 1. Create and activate virtual environment
```bash
python3 -m venv env
source env/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Create the PostgreSQL database
```bash
psql -U postgres -c "CREATE DATABASE lexiai;"
psql -U postgres -d lexiai -f sql/schema.sql
```

### 4. Seed the raw data
```bash
mkdir -p raw_data
python scripts/generate_data.py
```

### 5. Run the pipeline
```bash
cd scripts
python pipeline.py
```

### 6. Run analytics queries
```bash
psql -U postgres -d lexiai -f sql/analytics.sql
```

---

## Known Data Quality Issues

The following issues have been identified in the raw data through auditing. The pipeline is expected to detect and resolve them.

**legal_documents.csv**
- Document type case variants and typos (`'CONTRCT'`, `'employment'`, `'S.L.A.'`)
- Law firm name inconsistencies (`'sterling legal '`, `'Prime Attorney'`)
- Invalid and foreign jurisdictions (`'London'`, `'N/A'`, empty strings, `'LAGOS'`)
- Null document titles
- Future upload dates (data-entry errors)
- Zero and negative file sizes
- Exact duplicate rows and near-duplicate records with slightly shifted timestamps

**extracted_chunks.csv**
- Extraction confidence values above 1.0 (impossible — OCR pipeline bug)
- Low confidence scores below 0.70
- Oversized chunks with token count above 2,000
- Null and empty chunk text

**retrieval_logs.csv**
- Retrieval scores outside `[0, 1]`
- Inconsistent feedback values (`'Yes'`, `'helpful'`, `'1'`, `None`, `''`)
- Negative and zero response times
- Orphaned document references — IDs that do not exist in legal_documents

---

## Assignment Tasks

The following features are not yet implemented. Each is a self-contained extension to the existing pipeline. Complete them in any order unless a dependency is noted.

---

### Task 1 — Wire `clean_retrieval_logs` into the pipeline

**File:** `scripts/pipeline.py`

`clean_retrieval_logs` exists in `transform.py` and `validate_retrieval_logs` exists in `validate.py`, but neither is called anywhere. Retrieval logs are currently loaded to PostgreSQL raw — dirty feedback values, invalid scores, and orphaned document references included.

**Steps:**
1. In `pipeline.py`, import `clean_retrieval_logs` from `transform` and `validate_retrieval_logs` from `validate`
2. Call `validate_retrieval_logs(retrieval_logs, legal_documents)` after ingestion and print the report
3. Call `clean_retrieval_logs` with the `valid_doc_ids` argument to also drop orphaned references:
   ```python
   retrieval_logs = clean_retrieval_logs(
       retrieval_logs,
       valid_doc_ids=set(legal_documents['document_id'])
   )
   ```
4. Load the cleaned logs to PostgreSQL instead of the raw ones

**Expected outcome:** `retrieval_logs` in PostgreSQL contains only valid scores, canonical feedback values (`Helpful` / `Not Helpful`), positive response times, and no orphaned document references.

---

### Task 2 — Save a data quality report

**Files:** `scripts/validate.py`, `scripts/pipeline.py`

Validation results are currently printed to stdout and lost on every run. Save a structured before/after report so data quality can be tracked over time.

**Steps:**
1. In `validate.py`, write a function `save_quality_report(report: dict, path: str)` that serialises the report to JSON
2. In `pipeline.py`, build a report dictionary that captures:
   - Row counts before and after cleaning for each table
   - The full output of each validate function (before cleaning)
3. Call `save_quality_report` at the end of the pipeline, writing to `reports/quality_report.json`
4. Create the `reports/` directory if it does not exist

**Expected outcome:** A `reports/quality_report.json` file is created on every pipeline run, showing exactly how many rows were dropped per table and which validation checks fired.

---

### Task 3 — Add foreign key constraints to the schema

**File:** `sql/schema.sql`

The schema has no referential integrity. `extracted_chunks.document_id` and `retrieval_logs.retrieved_document_id` should reference `legal_documents.document_id`, and the `training_dataset` table is loaded by the pipeline but not defined in the schema.

**Steps:**
1. Add a `FOREIGN KEY` constraint on `extracted_chunks(document_id)` referencing `legal_documents(document_id)`
2. Add a `FOREIGN KEY` constraint on `retrieval_logs(retrieved_document_id)` referencing `legal_documents(document_id)`
3. Add a `CREATE TABLE training_dataset` definition that matches the columns produced by `build_training_dataset` in `transform.py`
4. Ensure Task 1 is complete first — the FK constraints will be violated if orphaned references remain in `retrieval_logs`

**Expected outcome:** Running `schema.sql` from scratch enforces referential integrity, and the pipeline can load all four tables without constraint errors.

---

### Task 4 — Replace print statements with structured logging

**Files:** `scripts/pipeline.py`

The pipeline uses `print()` for output. Replace this with Python's `logging` module so output is timestamped, levelled, and written to both the console and a persistent log file.

**Steps:**
1. Configure a logger at the top of `pipeline.py` that writes to both stdout and `logs/pipeline.log`
2. Replace every `print()` call with the appropriate log level (`logging.info`, `logging.warning`)
3. Log the row count of each DataFrame immediately after loading, after validation, and after cleaning:
   ```
   [2024-11-01 14:23:01] INFO — Loaded 102000 documents
   [2024-11-01 14:23:02] INFO — Cleaned documents: 102000 → 73412 rows
   ```
4. Create the `logs/` directory automatically if it does not exist

**Expected outcome:** Every pipeline run appends a timestamped log to `logs/pipeline.log`, and the console shows the same output.

---

### Task 5 — Accept command-line arguments in `generate_data.py`

**File:** `scripts/generate_data.py`

Row counts and the output directory are hardcoded. Add CLI arguments so the script can be configured for different environments without editing code.

**Steps:**
1. Use Python's `argparse` module to add the following optional arguments:

   | Argument | Default | Description |
   |---|---|---|
   | `--documents` | `100000` | Number of base document rows |
   | `--queries` | `50000` | Number of retrieval log entries |
   | `--output-dir` | `raw_data` | Directory to write CSVs to |

2. Pass these values through to `generate_documents()`, `generate_chunks()`, and `generate_retrieval_logs()`
3. Create the output directory automatically if it does not exist

**Example:**
```bash
# Default run
python scripts/generate_data.py

# Smaller run for local development
python scripts/generate_data.py --documents 1000 --queries 500 --output-dir dev_data
```

---

### Task 6 — Move database credentials to a `.env` file

**Files:** `scripts/load.py`, `requirements.txt`

The `DATABASE_URL` string is hardcoded in `load.py`. Credentials must never be hardcoded in source code — they should be read from environment variables.

**Steps:**
1. Add `python-dotenv` to `requirements.txt`
2. Create a `.env` file in the project root:
   ```
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=lexiai
   DB_USER=postgres
   DB_PASSWORD=postgres
   ```
3. Update `load.py` to read these values:
   ```python
   from dotenv import load_dotenv
   import os

   load_dotenv()
   DATABASE_URL = (
       f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
       f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
   )
   ```
4. Add `.env` to `.gitignore` so credentials are never committed

**Expected outcome:** The pipeline connects to PostgreSQL using values from `.env`, and changing the database requires only editing the `.env` file.

---

### Task 7 — Extend `analytics.sql` with three new queries

**File:** `sql/analytics.sql`

The current analytics file has four queries. Add the following three:

1. **Feedback rate by law firm** — For each law firm, show the total number of retrievals, how many were rated `Helpful`, and the helpfulness percentage. Order by helpfulness percentage ascending so the worst-performing firms appear first.

2. **Documents with no retrieval activity** — List all documents in `legal_documents` that have never appeared in `retrieval_logs`. Include `document_id`, `law_firm`, `document_type`, and `upload_date`.

3. **Chunk quality by document type** — For each document type, show:
   - Total number of chunks
   - Average `extraction_confidence`
   - Percentage of chunks with `token_count > 2000` (oversized rate)

   Order by average confidence ascending.

---

### Task 8 — Load data in batches

**File:** `scripts/load.py`

`load_to_postgres` loads entire DataFrames in a single call. For large tables — `extracted_chunks` can exceed 500,000 rows — this can exhaust memory and time out.

**Steps:**
1. Add a `chunksize` parameter to `load_to_postgres` (default: `10000`)
2. Use the `chunksize` argument in `df.to_sql(...)` — pandas supports this natively
3. Wrap the load with a `tqdm` progress bar that shows how many chunks have been written out of the total:
   ```
   Loading extracted_chunks: 45/52 chunks [00:23<00:04]
   ```
4. For the first chunk use `if_exists='replace'` to reset the table; use `if_exists='append'` for all subsequent chunks

**Expected outcome:** Large tables are written incrementally with visible progress, and memory usage stays flat regardless of DataFrame size.
