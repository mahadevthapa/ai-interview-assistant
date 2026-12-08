
from pathlib import Path
import pymupdf


def extract_text(file_path: str, file_type: str) -> str:
    """Extract text from PDF or TXT files."""

    if file_type == ".txt":
        text = Path(file_path).read_text(
            encoding="utf-8",
            errors="replace"
        )

    elif file_type == ".pdf":
        with pymupdf.open(file_path) as pdf:
            text = "\n".join(
                page.get_text() for page in pdf
            )

    else:
        raise ValueError("Unsupported file type")

    if not text.strip():
        raise ValueError(
            "No readable text found in the document"
        )

    return text
