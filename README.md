# resume-matcher-ai

Reproducible synthetic data for a resume-to-job matcher. Runs on a laptop CPU with no API keys.

## Setup (Python 3.11 to 3.13)

1. Create and activate a virtual environment:
   `python -m venv .venv` then `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
2. Install: `pip install -r requirements.txt`
3. Generate and test: `python -m matcher.data_gen && pytest`

## Sample output

```
candidates: 300
jobs: 60
outcomes: 1200
```

Files are written to `data/synthetic/` as JSONL.

## Data notes

- Seed 42 by default; change it with `--seed`.
- Timestamps fall between 1 January and 30 June 2026.
- Skills include mixed casing, stray spaces and aliases. Some profiles are sparse.
- `shortlisted` is random, weighted by skill overlap and experience. It is synthetic and says nothing about real hiring.
