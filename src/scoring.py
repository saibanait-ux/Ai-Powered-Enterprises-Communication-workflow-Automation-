def calculate_experience_score(experience, minimum):
    """Calculate a simple experience component."""

    if minimum <= 0:
        return 100.0

    return min(100.0, (experience / minimum) * 100)


def calculate_overall_score(
    skill_score,
    similarity_score,
    experience_score
):
    """Calculate the weighted candidate matching score."""

    score = (
        0.60 * skill_score
        + 0.30 * similarity_score
        + 0.10 * experience_score
    )

    return round(score, 2)
