import re


def extract_skills(text, required_skills):
    """Find required skills mentioned in resume text."""

    text = text.lower()
    matched = []

    for skill in required_skills:
        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(skill.lower())
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, text):
            matched.append(skill)

    missing = [
        skill for skill in required_skills
        if skill not in matched
    ]

    return matched, missing


def calculate_skill_score(matched, required):
    if not required:
        return 0.0

    return round(len(matched) / len(required) * 100, 2)
