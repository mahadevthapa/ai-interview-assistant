
from typing import List


def fixed_size_chunking(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200
) -> List[str]:
    """Split text into fixed-size overlapping chunks."""

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size"
        )

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def recursive_character_chunking(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200
) -> List[str]:
    """Split text using paragraph, sentence and word boundaries."""

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size"
        )

    separators = ["\n\n", "\n", ". ", " ", ""]

    def split_text(value: str, separator_index: int) -> List[str]:
        if len(value) <= chunk_size:
            return [value] if value.strip() else []

        if separator_index >= len(separators):
            return [
                value[i:i + chunk_size]
                for i in range(0, len(value), chunk_size)
            ]

        separator = separators[separator_index]

        if separator:
            parts = value.split(separator)
        else:
            parts = list(value)

        result = []
        current = ""

        for part in parts:
            candidate = (
                current + separator + part
                if current else part
            )

            if len(candidate) <= chunk_size:
                current = candidate
            else:
                if current:
                    result.extend(
                        split_text(current, separator_index + 1)
                    )

                if len(part) > chunk_size:
                    result.extend(
                        split_text(part, separator_index + 1)
                    )
                    current = ""
                else:
                    current = part

        if current:
            result.extend(
                split_text(current, separator_index + 1)
            )

        return result

    raw_chunks = split_text(text, 0)

    # Add overlap between consecutive chunks.
    chunks = []

    for index, chunk in enumerate(raw_chunks):
        if index > 0 and overlap > 0:
            prefix = raw_chunks[index - 1][-overlap:]
            chunk = prefix + chunk

        chunks.append(chunk.strip())

    return [chunk for chunk in chunks if chunk]


def create_chunks(
    text: str,
    strategy: str
) -> List[str]:

    if strategy == "fixed":
        return fixed_size_chunking(text)

    if strategy == "recursive":
        return recursive_character_chunking(text)

    raise ValueError(
        "Strategy must be 'fixed' or 'recursive'"
    )
