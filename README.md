# Parasail Document Screener

Small local evaluation harness for Parasail serverless document screening.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```bash
PARASAIL_API_KEY=your_key
PARASAIL_MODEL=your_model
```

The app defaults to:

```bash
PARASAIL_BASE_URL=https://api.parasail.io/v1
```

## Run

```bash
streamlit run app.py
```

Upload one or more PDF/TXT files, enter a review scope, then run:

- `Run single pass` for one sequential Parasail serverless benchmark.
- `Run repeated benchmark x3` for output stability and latency variance.
- `Run long-document stress` for a large document with many chunks.

## What Gets Logged

Per-request logs are written to:

```text
data/runs/{run_id}_requests.jsonl
```

Run summaries are written to:

```text
data/runs/{run_id}_summary.json
data/runs/{run_id}_results.json
```

Uploaded files are stored under:

```text
data/uploads/
```

Generated runtime data is ignored by git.

## MVP Limits

- Parasail serverless only.
- Relevance screening only.
- Sequential processing by default.
- Local JSON/JSONL storage only.
- No database, workers, batch submission, dedicated endpoint support, or prompt editor.

## Verify

```bash
python -m compileall app.py screener tests
pytest -q
```
