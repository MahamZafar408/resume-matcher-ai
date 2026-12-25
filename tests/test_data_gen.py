import hashlib
import json

from matcher.data_gen import generate_dataset, write_dataset

# Fingerprint of seed=42; catches drift between machines or code changes
EXPECTED_SHA256 = "f782b60f7062d82e724e2c47a1bb8803cb2691d8206dad76bf3fd5140872f242"


def test_same_seed_is_identical():
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)
    assert run1 == run2


def test_matches_reference_fingerprint():
    payload = json.dumps(generate_dataset(seed=42), sort_keys=True).encode()
    assert hashlib.sha256(payload).hexdigest() == EXPECTED_SHA256


def test_written_files_are_byte_identical(tmp_path):
    write_dataset(generate_dataset(seed=42), tmp_path / "a")
    write_dataset(generate_dataset(seed=42), tmp_path / "b")
    for name in ("candidates", "jobs", "outcomes"):
        file = f"{name}.jsonl"
        assert (tmp_path / "a" / file).read_bytes() == (tmp_path / "b" / file).read_bytes()


def test_different_seed_differs():
    assert generate_dataset(seed=42) != generate_dataset(seed=7)


def test_counts_and_integrity():
    data = generate_dataset(seed=42)
    assert [len(data[k]) for k in ("candidates", "jobs", "outcomes")] == [300, 60, 1200]
    jobs = {job["job_id"]: job for job in data["jobs"]}
    assert len({(o["candidate_id"], o["job_id"]) for o in data["outcomes"]}) == 1200
    for outcome in data["outcomes"]:
        assert jobs[outcome["job_id"]]["created_at"] <= outcome["applied_at"] < "2026-07-01"
        assert outcome["shortlisted"] in (0, 1)


def test_data_is_messy():
    candidates = generate_dataset(seed=42)["candidates"]
    skills = {s for c in candidates for s in c["raw_skills"]}
    assert {"Python", "python ", "Node.js", "NodeJS"} <= skills
    assert any(c["years_exp"] == 0 for c in candidates)
    assert any(not c["raw_skills"] for c in candidates)
