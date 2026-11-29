import json
import re
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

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


st.set_page_config(
    page_title="Resume Screening Tool",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Automated Resume Screening Tool")
st.write(
    "Analyze resumes against job requirements "
    "and organize candidates for human review."
)

job_description = st.text_area(
    "Enter Job Description",
    height=180,
    value=(
        "Python Developer with Python, SQL, Pandas, "
        "Machine Learning, FastAPI and Git skills."
    )
)

skills_input = st.text_input(
    "Required Skills (comma separated)",
    "Python, SQL, Pandas, NumPy, Machine Learning, FastAPI, Git"
)

minimum_experience = st.number_input(
    "Minimum Experience (years)",
    min_value=0.0,
    value=1.0,
    step=0.5
)

threshold = st.slider(
    "Review shortlist threshold (%)",
    0, 100, 70
)

uploaded_files = st.file_uploader(
    "Upload resumes",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True
)


def get_experience(text):
    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+of\s+experience",
        r"experience\s*:\s*(\d+(?:\.\d+)?)\s*\+?\s*years?"
    ]

    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return float(match.group(1))

    return 0.0


if st.button("Analyze Resumes", type="primary"):

    if not uploaded_files:
        st.warning("Please upload at least one resume.")

    elif not job_description.strip():
        st.warning("Please enter a job description.")

    else:
        required_skills = [
            skill.strip()
            for skill in skills_input.split(",")
            if skill.strip()
        ]

        results = []
        clean_job = clean_text(job_description)

        with st.spinner("Analyzing resumes..."):

            for uploaded in uploaded_files:

                try:
                    suffix = Path(uploaded.name).suffix.lower()

                    with tempfile.NamedTemporaryFile(
                        suffix=suffix
                    ) as temp:

                        temp.write(uploaded.getvalue())
                        temp.flush()

                        original_text = extract_resume_text(
                            temp.name
                        )

                    if not original_text.strip():
                        st.warning(
                            f"No readable text in {uploaded.name}"
                        )
                        continue

                    cleaned = clean_text(original_text)

                    matched, missing = extract_skills(
                        cleaned, required_skills
                    )

                    skill_score = calculate_skill_score(
                        matched, required_skills
                    )

                    similarity = calculate_similarity(
                        cleaned, clean_job
                    )

                    experience = get_experience(original_text)

                    experience_score = calculate_experience_score(
                        experience, minimum_experience
                    )

                    overall = calculate_overall_score(
                        skill_score,
                        similarity,
                        experience_score
                    )

                    results.append({
                        "candidate": uploaded.name,
                        "experience_years": experience,
                        "matched_skills": ", ".join(matched),
                        "missing_skills": ", ".join(missing),
                        "skill_score": skill_score,
                        "similarity_score": similarity,
                        "experience_score": experience_score,
                        "overall_score": overall
                    })

                except Exception as error:
                    st.error(
                        f"Error processing {uploaded.name}: {error}"
                    )

        if results:
            ranked = rank_candidates(results)

            for candidate in ranked:
                candidate["status"] = assign_review_status(
                    candidate["overall_score"], threshold
                )

            dataframe = pd.DataFrame(ranked)

            st.success("Resume analysis completed!")

            first, second = st.columns(2)

            first.metric("Resumes processed", len(ranked))

            second.metric(
                "Review shortlist",
                sum(
                    row["status"] == "Review shortlist"
                    for row in ranked
                )
            )

            st.subheader("Candidate Ranking")
            st.dataframe(dataframe, use_container_width=True)

            st.subheader("Matching Score Chart")
            st.bar_chart(
                dataframe.set_index("candidate")["overall_score"]
            )

            csv = dataframe.to_csv(index=False).encode("utf-8")

            st.download_button(
                "Download Screening Report",
                data=csv,
                file_name="screening_report.csv",
                mime="text/csv"
            )

            st.caption(
                "Scores are experimental decision-support measures. "
                "Recruiters must review original resumes."
                  )
