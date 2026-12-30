import json
import re
import sys
from pathlib import Path


SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C", "C++", "C#", "SQL",
    "HTML", "CSS", "React", "Angular", "Node.js", "Django", "Flask",
    "FastAPI", ".NET", "AWS", "Azure", "Google Cloud", "Docker",
    "Kubernetes", "Git", "Linux", "Excel", "Power BI", "Tableau",
    "Machine Learning", "Deep Learning", "Data Analysis", "Pandas", "NumPy",
    "Scikit-learn", "TensorFlow", "PyTorch", "Communication",
    "Project Management", "Leadership", "Agile", "Scrum", "Salesforce",
]

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)


MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
MONTH_WORD = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
YEAR = r"(?:19|20)\d{2}"
DATE_TOKEN = rf"(?:{MONTH_WORD}\s+{YEAR}|(?:0?[1-9]|1[0-2])/{YEAR}|{YEAR}|Present|Current|Now)"
DATE_RANGE_RE = re.compile(
    rf"(?<!\w)({DATE_TOKEN})\s*(?:-|–|—|to)\s*({DATE_TOKEN})(?!\w)",
    re.IGNORECASE,
)

NAME_LINE_RE = re.compile(r"^[A-Za-z][A-Za-z.'’-]*(?:\s+[A-Za-z][A-Za-z.'’-]*){1,4}$")
NOT_NAMES = {
    "resume", "curriculum vitae", "professional summary", "summary",
    "contact", "contact details", "work experience", "experience",
    "professional experience", "education", "skills", "projects",
}


REFERENCE_YEAR = 2026
REFERENCE_MONTH = 12


def extract_email(text):
    match = EMAIL_RE.search(text)
    return match.group(0) if match else ""


def extract_name(text):
    for line in text.splitlines()[:15]:
        candidate = line.strip().strip("|•- ")
        if not candidate or candidate.lower() in NOT_NAMES:
            continue
        if "@" in candidate or any(char.isdigit() for char in candidate):
            continue
        if NAME_LINE_RE.fullmatch(candidate):
            return candidate
    return ""


def _date_to_month_index(value, is_end=False):
    """Convert a supported date into a month index, or return None."""
    value = value.strip()
    if value.lower() in {"present", "current", "now"}:
        return REFERENCE_YEAR * 12 + REFERENCE_MONTH - 1

    numeric = re.fullmatch(r"(0?[1-9]|1[0-2])/((?:19|20)\d{2})", value)
    if numeric:
        month = int(numeric.group(1))
        year = int(numeric.group(2))
        return year * 12 + month - 1

    named = re.fullmatch(r"([A-Za-z]+)\s+((?:19|20)\d{2})", value)
    if named:
        month = MONTHS.get(named.group(1)[:3].lower())
        if month is None:
            return None
        year = int(named.group(2))
        return year * 12 + month - 1

    year_only = re.fullmatch(r"((?:19|20)\d{2})", value)
    if year_only:
        year = int(year_only.group(1))
        # With year-only dates, count the full calendar year.
        month = 12 if is_end else 1
        return year * 12 + month - 1

    return None


def extract_experience(text):
   
    ranges = []
    for match in DATE_RANGE_RE.finditer(text):
        start = _date_to_month_index(match.group(1), is_end=False)
        end = _date_to_month_index(match.group(2), is_end=True)
        if start is not None and end is not None and end >= start:
            ranges.append((start, end))

    if not ranges:
        return 0.0

    ranges.sort()
    total_months = 0
    current_start, current_end = ranges[0]

    for start, end in ranges[1:]:
        # Merge overlapping or directly adjacent date ranges.
        if start <= current_end + 1:
            current_end = max(current_end, end)
        else:
            total_months += current_end - current_start + 1
            current_start, current_end = start, end

    total_months += current_end - current_start + 1
    return round(total_months / 12, 1)


def extract_skills(text):
    found = []
    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)
    return sorted(found, key=str.lower)


def extract(text):
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "experience_years": extract_experience(text),
        "skills": extract_skills(text),
    }


def read_resume(path):
    path = Path(path)

    if path.suffix.lower() == ".pdf":
        try:
            import pymupdf
        except ImportError as error:
            raise RuntimeError(
            ) from error

        with pymupdf.open(path) as document:
            return "\n".join(page.get_text() for page in document)

    return path.read_text(encoding="utf-8", errors="replace")


def main():
    if len(sys.argv) != 2:
        print("Usage: python extractor.py path/to/resume.pdf", file=sys.stderr)
        return 2

    resume_path = Path(sys.argv[1])
    if not resume_path.is_file():
        print(f"File not found: {resume_path}", file=sys.stderr)
        return 2

    try:
        text = read_resume(resume_path)
    except Exception as error:
        print(f"Could not read resume: {error}", file=sys.stderr)
        return 2

    if not text.strip():
        print("No selectable text found. This PDF may be scanned and need OCR.", file=sys.stderr)
        return 2

    print(json.dumps(extract(text), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
