"""Seeded synthetic candidates, jobs and application outcomes.

All randomness comes from one local ``random.Random(seed)`` and all dates are
offsets from a fixed start, so the same seed always gives the same bytes.
"""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

START = datetime(2026, 1, 1, tzinfo=timezone.utc)
END = datetime(2026, 7, 1, tzinfo=timezone.utc)
STAMP = "%Y-%m-%dT%H:%M:%SZ"

# Canonical skill -> messy spellings seen in real resumes
SKILLS = {
    "Python": ["Python", "python ", "PYTHON", "Python3"],
    "Node.js": ["Node.js", "NodeJS", "node js", "Node"],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "TypeScript": ["TypeScript", "Typescript", "TS"],
    "React": ["React", "ReactJS", "react.js"],
    "SQL": ["SQL", "sql", " Sql"],
    "PostgreSQL": ["PostgreSQL", "Postgres", "postgresql"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "Django": ["Django", "django "],
    "Docker": ["Docker", "docker"],
    "AWS": ["AWS", "aws", "Amazon Web Services"],
    "Git": ["Git", "git", "GIT"],
    "Machine Learning": ["Machine Learning", "machine learning", "ML"],
    "scikit-learn": ["scikit-learn", "sklearn", "Scikit Learn"],
    "PyTorch": ["PyTorch", "pytorch", "Torch"],
    "Excel": ["Excel", "MS Excel", "excel"],
}
CANONICAL = {v.strip().lower(): name for name, variants in SKILLS.items() for v in variants}
ROLES = {
    "ML Engineer": ["Python", "Machine Learning", "scikit-learn", "PyTorch", "Docker", "SQL", "Git"],
    "Backend Developer": ["Python", "Node.js", "FastAPI", "Django", "PostgreSQL", "SQL", "Docker", "Git"],
    "Frontend Developer": ["JavaScript", "TypeScript", "React", "Node.js", "Git"],
    "Data Analyst": ["SQL", "Excel", "Python", "PostgreSQL", "scikit-learn"],
    "Cloud Engineer": ["AWS", "Docker", "Python", "Git", "PostgreSQL"],
}
CITIES = ["Islamabad", "Rawalpindi", "Lahore", "Karachi", "Peshawar", "Faisalabad", "Multan", "Quetta"]


def _candidate(rng: random.Random, number: int) -> dict:
    role = rng.choice(list(ROLES))
    sparse = rng.random() < 0.15
    years = 0 if sparse or rng.random() < 0.15 else rng.randint(1, 10)
    count = rng.randint(0, 2) if sparse else rng.randint(3, min(6, len(ROLES[role])))
    skills = rng.sample(ROLES[role], count)
    raw = [rng.choice(SKILLS[s]) for s in skills]
    if sparse:
        text = "Fresh graduate looking for an opportunity."
    else:
        level = "Fresh graduate" if years == 0 else f"{years} years of experience"
        text = f"{level} seeking a {role} role. Skills: {', '.join(raw)}."
    return {
        "candidate_id": f"C{number:04d}",
        "city": rng.choice(CITIES),
        "years_exp": years,
        "raw_skills": raw,
        "resume_text": text,
    }


def _job(rng: random.Random, number: int) -> dict:
    role = rng.choice(list(ROLES))
    picked = rng.sample(ROLES[role], 5)
    created = START + timedelta(seconds=rng.randrange(150 * 86400))
    return {
        "job_id": f"J{number:03d}",
        "title": role,
        "required_skills": picked[:3],
        "preferred_skills": picked[3:],
        "created_at": created.strftime(STAMP),
    }


def _outcome(rng: random.Random, candidate: dict, job: dict) -> dict:
    have = {CANONICAL[s.strip().lower()] for s in candidate["raw_skills"]}
    required = len(have & set(job["required_skills"])) / len(job["required_skills"])
    preferred = len(have & set(job["preferred_skills"])) / len(job["preferred_skills"])
    chance = 0.03 + 0.60 * required + 0.20 * preferred + 0.01 * candidate["years_exp"]

    created = datetime.strptime(job["created_at"], STAMP).replace(tzinfo=timezone.utc)
    applied = created + timedelta(seconds=rng.randrange(int((END - created).total_seconds())))
    return {
        "candidate_id": candidate["candidate_id"],
        "job_id": job["job_id"],
        "applied_at": applied.strftime(STAMP),
        "shortlisted": int(rng.random() < chance),
    }


def generate_dataset(seed: int = 42) -> dict:
    """Return 300 candidates, 60 jobs and 1,200 unique applications."""
    rng = random.Random(seed)
    candidates = [_candidate(rng, i) for i in range(1, 301)]
    jobs = [_job(rng, i) for i in range(1, 61)]
    pairs = rng.sample(range(len(candidates) * len(jobs)), 1200)
    outcomes = [_outcome(rng, candidates[p // len(jobs)], jobs[p % len(jobs)]) for p in pairs]
    outcomes.sort(key=lambda o: (o["applied_at"], o["candidate_id"], o["job_id"]))
    return {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}


def write_dataset(dataset: dict, out_dir: Path) -> None:
    """Write one JSONL file per table, with LF line endings on every OS."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in dataset.items():
        with open(out_dir / f"{name}.jsonl", "w", encoding="utf-8", newline="\n") as handle:
            for row in rows:
                handle.write(json.dumps(row, sort_keys=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the synthetic dataset.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("data/synthetic"))
    args = parser.parse_args()
    dataset = generate_dataset(args.seed)
    write_dataset(dataset, args.out)
    for name, rows in dataset.items():
        print(f"{name}: {len(rows)}")


if __name__ == "__main__":
    main()
