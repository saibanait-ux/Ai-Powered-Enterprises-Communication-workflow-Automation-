
import csv
import json
import math
import re
from collections import Counter
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    try:
        from PyPDF2 import PdfReader
    except ImportError:
        PdfReader = None

try:
    import docx
except ImportError:
    docx = None

BASE_DIR = Path(__file__).resolve().parent


def ensure_sample_files():
    """Creates sample data/ and resumes/ files if they do not exist."""
    data_dir = BASE_DIR / "data"
    resumes_dir = BASE_DIR / "resumes"
    data_dir.mkdir(exist_ok=True)
    resumes_dir.mkdir(exist_ok=True)

    job_path = data_dir / "job_description.txt"
    skills_path = data_dir / "required_skills.json"

    if not job_path.exists():
        job_path.write_text(
            "We are looking for a Python Developer with 2+ years of experience "
            "in Python, SQL, REST APIs, Git, and problem solving.",
            encoding="utf-8",
        )

    if not skills_path.exists():
        skills_path.write_text(
            json.dumps(
                {
                    "required_skills": ["python", "sql", "git", "rest api"],
                    "minimum_experience": 2,
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    if not any(resumes_dir.iterdir()):
        sample_resume = resumes_dir / "sample_candidate.txt"
        sample_resume.write_text(
            "John Doe\n"
            "Software Engineer with 3 years of experience.\n"
            "Skills: Python, SQL, Git, Docker, REST API.\n",
            encoding="utf-8",
        )


def extract_resume_text(file_path: Path) -> str:
    """Extract text from .txt, .pdf, or .docx files."""
    ext = file_path.suffix.lower()

    if ext == ".txt":
        return file_path.read_text(encoding="utf-8", errors="ignore")

    if ext == ".pdf":
        if PdfReader is None:
            raise ImportError("Missing PDF library. Run: pip install pypdf")
        reader = PdfReader(str(file_path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if ext == ".docx":
        if docx is None:
            raise ImportError("Missing DOCX library. Run: pip install python-docx")
        doc = docx.Document(str(file_path))
        return "\n".join(p.text for p in doc.paragraphs)

    return ""


def clean_text(text: str) -> str:
    """Lowercase and normalize whitespace/punctuation."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_skills(cleaned_text: str, required_skills: list[str]) -> tuple[list[str], list[str]]:
    """Return lists of matched and missing skills."""
    matched = []
    missing = []
    for skill in required_skills:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, cleaned_text):
            matched.append(skill)
        else:
            missing.append(skill)
    return matched, missing


def calculate_skill_score(matched: list[str], required_skills: list[str]) -> float:
    if not required_skills:
        return 100.0
    return round((len(matched) / len(required_skills)) * 100, 2)


def calculate_similarity(resume_text: str, job_text: str) -> float:
    """Compute cosine similarity between resume and job description."""
    resume_counts = Counter(resume_text.split())
    job_counts = Counter(job_text.split())

    common = set(resume_counts.keys()) & set(job_counts.keys())
    dot_product = sum(resume_counts[w] * job_counts[w] for w in common)

    mag_resume = math.sqrt(sum(v * v for v in resume_counts.values()))
    mag_job = math.sqrt(sum(v * v for v in job_counts.values()))

    if not mag_resume or not mag_job:
        return 0.0
    return round((dot_product / (mag_resume * mag_job)) * 100, 2)


def extract_experience(text: str) -> float:
    """Best-effort experience extraction."""
    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+experience",
        r"experience\s*:\s*(\d+(?:\.\d+)?)\s*\+?\s*years?",
    ]
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return float(match.group(1))
    return 0.0


def calculate_experience_score(experience: float, minimum_experience: float) -> float:
    if minimum_experience <= 0:
        return 100.0
    return round(min(experience / minimum_experience, 1.0) * 100, 2)


def calculate_overall_score(skill_score: float, similarity_score: float, experience_score: float) -> float:
    weighted = (0.5 * skill_score) + (0.3 * similarity_score) + (0.2 * experience_score)
    return round(weighted, 2)


def rank_candidates(candidates: list[dict]) -> list[dict]:
    return sorted(candidates, key=lambda c: c["overall_score"], reverse=True)


def assign_review_status(overall_score: float) -> str:
    if overall_score >= 75:
        return "Shortlisted"
    if overall_score >= 50:
        return "Needs Review"
    return "Rejected"


def generate_report(ranked_candidates: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "candidate",
        "experience_years",
        "matched_skills",
        "missing_skills",
        "skill_score",
        "similarity_score",
        "experience_score",
        "overall_score",
        "status",
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(ranked_candidates)


def main():
    print("=" * 55)
    print("       AUTOMATED RESUME SCREENING TOOL")
    print("=" * 55)

    ensure_sample_files()

    job_path = BASE_DIR / "data" / "job_description.txt"
    skills_path = BASE_DIR / "data" / "required_skills.json"
    resumes_path = BASE_DIR / "resumes"

    job_description = job_path.read_text(encoding="utf-8")

    with open(skills_path, encoding="utf-8") as file:
        settings = json.load(file)

    required_skills = settings["required_skills"]
    minimum_experience = settings.get("minimum_experience", 0)

    clean_job = clean_text(job_description)
    candidates = []
    supported = {".pdf", ".docx", ".txt"}

    for resume_path in sorted(resumes_path.iterdir()):
        if resume_path.suffix.lower() not in supported:
            continue

        print(f"\nProcessing: {resume_path.name}")

        try:
            original_text = extract_resume_text(resume_path)

            if not original_text.strip():
                print("Warning: No readable text found.")
                continue

            clean_resume = clean_text(original_text)
            matched, missing = extract_skills(clean_resume, required_skills)
            skill_score = calculate_skill_score(matched, required_skills)
            similarity_score = calculate_similarity(clean_resume, clean_job)
            experience = extract_experience(original_text)
            experience_score = calculate_experience_score(experience, minimum_experience)
            overall_score = calculate_overall_score(
                skill_score,
                similarity_score,
                experience_score,
            )

            candidates.append({
                "candidate": resume_path.name,
                "experience_years": experience,
                "matched_skills": ", ".join(matched),
                "missing_skills": ", ".join(missing),
                "skill_score": skill_score,
                "similarity_score": similarity_score,
                "experience_score": experience_score,
                "overall_score": overall_score,
            })

            print("Resume processed successfully.")

        except Exception as error:
            print(f"Could not process resume: {error}")

    if not candidates:
        print("\nNo readable resumes were processed.")
        return

    ranked = rank_candidates(candidates)

    for candidate in ranked:
        candidate["status"] = assign_review_status(candidate["overall_score"])

    print("\n" + "=" * 70)
    print("                  SCREENING RESULTS")
    print("=" * 70)

    for rank, candidate in enumerate(ranked, start=1):
        print(
            f"{rank}. {candidate['candidate']} | "
            f"Score: {candidate['overall_score']}% | "
            f"{candidate['status']}"
        )

    output_path = BASE_DIR / "outputs" / "screening_report.csv"
    generate_report(ranked, output_path)

    print("\nCSV report generated successfully!")
    print(f"Location: {output_path}")
    print("\nAll results are for human review.")


if __name__ == "__main__":
    main()
