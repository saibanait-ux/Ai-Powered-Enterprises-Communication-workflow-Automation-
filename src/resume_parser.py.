from pathlib import Path
import pdfplumber
from docx import Document


def extract_resume_text(file_path):
    """Extract text from PDF, DOCX or TXT resumes."""

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".txt":
        return path.read_text(encoding="utf-8")

    if extension == ".pdf":
        text = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text.append(page.extract_text() or "")
        return "\n".join(text)

    if extension == ".docx":
        document = Document(path)
        paragraphs = [p.text for p in document.paragraphs]

        for table in document.tables:
            for row in table.rows:
                paragraphs.append(
                    " ".join(cell.text for cell in row.cells)
                )

        return "\n".join(paragraphs)

    raise ValueError(f"Unsupported file format: {extension}")
