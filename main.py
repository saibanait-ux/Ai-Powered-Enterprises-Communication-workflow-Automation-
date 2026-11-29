import json
import re
from pathlib import Path

from src.resume_parser import extract_resume_text
from src.text_cleaner import clean_text
from src.skill_extractor import (
    extract_skills,
    calculate_skill_score
)
from src.similarity import calculate_similarity
from src.scoring import (
    calculate_experience_score,
    calculate_overall_score
)
from src.candidate_ranker import (
    rank_candidates,
    assign_review_status
)
from src.report_generator import generate_report


BASE_DIR = Path(__file__).resolve().parent


def extract_experience(text):
    """Best-effort experience extraction."""

    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+experience",
        r"experience\s*:\s*(\d+(?:\.\d+)?)\s*\+?\s*years?"
    ]

    for pattern in patterns:
        match = re.search(pattern, text.lower())

        if match:
            return float(match.group(1))

    return 0.0


def main():
    print("=" * 55)
    print("       AUTOMATED RESUME SCREENING TOOL")
    print("=" * 55)

    job_path = BASE_DIR / "data" / "job_description.txt"
    skills_path = BASE_DIR / "data" / "required_skills.json"
    resumes_path = BASE_DIR / "resumes"

    job_description = job_path.read_text(encoding="utf-8")

    with open(skills_path, encoding="utf-8") as file:
        settings = json.load(file)

    required_skills = settings["required_skills"]
    minimum_experience = settings.get(
        "minimum_experience", 0
    )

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

            matched, missing = extract_skills(
                clean_resume, required_skills
            )

            skill_score = calculate_skill_score(
                matched, required_skills
            )

            similarity_score = calculate_similarity(
                clean_resume, clean_job
            )

            experience = extract_experience(original_text)

            experience_score = calculate_experience_score(
                experience, minimum_experience
            )

            overall_score = calculate_overall_score(
                skill_score,
                similarity_score,
                experience_score
            )

            candidates.append({
                "candidate": resume_path.name,
                "experience_years": experience,
                "matched_skills": ", ".join(matched),
                "missing_skills": ", ".join(missing),
                "skill_score": skill_score,
                "similarity_score": similarity_score,
                "experience_score": experience_score,
                "overall_score": overall_score
            })

            print("Resume processed successfully.")

        except Exception as error:
            print(f"Could not process resume: {error}")

    if not candidates:
        print("\nNo readable resumes were processed.")
        return

    ranked = rank_candidates(candidates)

    for candidate in ranked:
        candidate["status"] = assign_review_status(
            candidate["overall_score"]
        )

    print("\n" + "=" * 70)
    print("                  SCREENING RESULTS")
    print("=" * 70)

    for rank, candidate in enumerate(ranked, start=1):
        print(
            f"{rank}. {candidate['candidate']} | "
            f"Score: {candidate['overall_score']}% | "
            f"{candidate['status']}"
        )

    output_path = (
        BASE_DIR / "outputs" / "screening_report.csv"
    )

    generate_report(ranked, output_path)

    print("\nCSV report generated successfully!")
    print(f"Location: {output_path}")
    print("\nAll results are for human review.")


if __name__ == "__main__":
    main()
