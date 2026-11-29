# Project Architecture

## Input
- Candidate resumes
- Job description
- Required skills
- Minimum experience

## Processing
1. Resume text extraction
2. Text cleaning
3. Skill identification
4. TF-IDF vectorization
5. Cosine similarity
6. Weighted score calculation
7. Candidate ranking

## Output
- Matching scores
- Matched and missing skills
- Recruiter review categories
- CSV screening report

## Scoring Formula

Overall Score =
(0.60 × Skill Coverage) +
(0.30 × Text Similarity) +
(0.10 × Experience Score)

## Responsible Use

This prototype supports human review.
It does not make autonomous hiring or rejection decisions.
