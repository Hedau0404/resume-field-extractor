"""Evaluate extractor.py using manually written labels in data/labels.json.

Commands:
    python evaluate.py --make-template
    python evaluate.py
"""

import argparse
import json
from pathlib import Path

from extractor import extract, read_resume

ROOT = Path(__file__).resolve().parent
RESUME_DIR = ROOT / "data" / "resumes"
LABELS_PATH = ROOT / "data" / "labels.json"
FIELDS = ("name", "email", "experience_years", "skills")

FAILURE_REASONS = {
    "name": "The name rule only accepts a person-like line near the top of the file.",
    "email": "The email rule looks for a standard email address; unusual or missing formats may be missed.",
    "experience_years": "The date rule may miss an unsupported date format or count education dates as work experience.",
    "skills": "Only skills in the SKILLS list in extractor.py are returned.",
}


def make_template(resume_files):
    """Create empty label entries so the user can fill in correct answers."""
    if LABELS_PATH.exists():
        existing = json.loads(LABELS_PATH.read_text(encoding="utf-8"))
        if existing:
            raise ValueError("labels.json already contains data; refusing to overwrite it.")

    template = {
        path.name: {
            "name": "",
            "email": "",
            "experience_years": 0.0,
            "skills": [],
        }
        for path in resume_files
    }
    LABELS_PATH.write_text(json.dumps(template, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Created {LABELS_PATH.relative_to(ROOT)} with {len(template)} blank entries.")
    print("Open labels.json and manually replace every blank value using the original resumes.")


def normalize_text(value):
    return " ".join(str(value).strip().lower().split())


def field_matches(field, actual, expected):
    if field in ("name", "email"):
        return normalize_text(actual) == normalize_text(expected)

    if field == "skills":
        actual_set = {normalize_text(item) for item in actual}
        expected_set = {normalize_text(item) for item in expected}
        return actual_set == expected_set

    if field == "experience_years":
        # The extractor rounds to one decimal place; accept a difference up to 0.1 year.
        try:
            return abs(float(actual) - float(expected)) <= 0.1
        except (TypeError, ValueError):
            return False

    return actual == expected


def extract_experiment(text):
    """Experiment: lowercase all text before extraction.

    The extractor already uses case-insensitive matching, so this change is
    expected not to improve the field scores. It is included as a small,
    reproducible example of a change that was tried and did not help.
    """
    return extract(text.lower())


def calculate_scores(rows, extractor_function):
    results = []
    counts = {field: 0 for field in FIELDS}

    for filename, text, expected in rows:
        actual = extractor_function(text)
        mismatches = []
        for field in FIELDS:
            if field_matches(field, actual[field], expected[field]):
                counts[field] += 1
            else:
                mismatches.append(field)

        results.append({
            "filename": filename,
            "actual": actual,
            "expected": expected,
            "mismatches": mismatches,
        })

    total = len(rows)
    scores = {
        field: {"correct": counts[field], "total": total, "percent": (counts[field] / total * 100) if total else 0.0}
        for field in FIELDS
    }
    return scores, results


def print_scores(title, scores):
    print(f"\n{title}")
    print("Field               Correct   Total   Accuracy")
    print("------------------------------------------------")
    for field in FIELDS:
        item = scores[field]
        print(f"{field:<19} {item['correct']:>3}       {item['total']:<3}     {item['percent']:>6.1f}%")
    correct = sum(item["correct"] for item in scores.values())
    total = sum(item["total"] for item in scores.values())
    overall = (correct / total * 100) if total else 0.0
    print(f"{'All fields':<19} {correct:>3}       {total:<3}     {overall:>6.1f}%")


def print_worst_failures(results, limit=5):
    failures = [row for row in results if row["mismatches"]]
    failures.sort(key=lambda row: (-len(row["mismatches"]), row["filename"].lower()))

    print(f"\nFive worst failures (showing up to {limit}; most incorrect fields first)")
    if not failures:
        print("No field mismatches were found.")
        return

    for number, row in enumerate(failures[:limit], start=1):
        print(f"\n{number}. {row['filename']} — {len(row['mismatches'])} field(s) incorrect")
        for field in row["mismatches"]:
            print(f"   {field}: expected={row['expected'][field]!r}; predicted={row['actual'][field]!r}")
            print(f"   Possible reason: {FAILURE_REASONS[field]}")


def main():
    parser = argparse.ArgumentParser(description="Evaluate the simple resume extractor.")
    parser.add_argument("--make-template", action="store_true", help="create blank labels for all PDF resumes")
    args = parser.parse_args()

    resume_files = sorted(list(RESUME_DIR.glob("*.pdf")) + list(RESUME_DIR.glob("*.txt")))
    if args.make_template:
        try:
            make_template(resume_files)
        except (ValueError, json.JSONDecodeError) as error:
            parser.error(str(error))
        return 0

    if len(resume_files) < 20:
        parser.error(f"Found {len(resume_files)} PDF/TXT resumes in data/resumes; add at least 20.")

    if not LABELS_PATH.is_file():
        parser.error("data/labels.json is missing. Run: python evaluate.py --make-template")

    try:
        labels = json.loads(LABELS_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        parser.error(f"labels.json is not valid JSON: {error}")

    if not isinstance(labels, dict):
        parser.error("labels.json must be a JSON object keyed by resume filename.")

    resume_names = {path.name for path in resume_files}
    label_names = set(labels)
    if resume_names != label_names:
        missing = sorted(resume_names - label_names)
        extra = sorted(label_names - resume_names)
        parser.error(f"Resume/label filenames do not match. Missing labels: {missing}; extra labels: {extra}")

    rows = []
    for path in resume_files:
        expected = labels[path.name]
        if not isinstance(expected, dict):
            parser.error(f"Label for {path.name} must be a JSON object.")
        missing_fields = [field for field in FIELDS if field not in expected]
        if missing_fields:
            parser.error(f"Label for {path.name} is missing fields: {missing_fields}")
        if not isinstance(expected["skills"], list):
            parser.error(f"The skills label for {path.name} must be a list.")
        try:
            text = read_resume(path)
        except Exception as error:
            parser.error(f"Could not read {path.name}: {error}")
        if not text.strip():
            parser.error(f"No selectable text found in {path.name}. If it is a scanned PDF, run OCR first.")
        rows.append((path.name, text, expected))

    baseline_scores, baseline_results = calculate_scores(rows, extract)
    experiment_scores, _ = calculate_scores(rows, extract_experiment)

    print(f"Evaluated {len(rows)} resumes from data/resumes/")
    print_scores("Baseline: normal extraction", baseline_scores)
    print_scores("Experiment: lowercase all resume text first", experiment_scores)
    print("\nExperiment conclusion: compare the two tables. The code uses case-insensitive rules already,")
    print("so lowercasing the input is expected to leave the scores unchanged.")
    print_worst_failures(baseline_results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
