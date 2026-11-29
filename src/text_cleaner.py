import re


def clean_text(text):
    """Normalize resume and job description text."""

    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-z0-9+#./ -]", " ", text)

    return text.strip()
