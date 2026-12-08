
import os
import tempfile

from sqlalchemy.orm import Session

from app.models.database_models import Document
from app.services.extraction_service import extract_text
from app.services.chunking_service import create_chunks
from app.services.vector_service import vector_service


def ingest_document(
    file_content: bytes,
    filename: str,
    strategy: str,
    db: Session
) -> dict:

    extension = os.path.splitext(filename)[1].lower()

    if extension not in [".pdf", ".txt"]:
        raise ValueError("Only PDF and TXT files are supported")

    if not file_content:
        raise ValueError("Uploaded file is empty")

    if strategy not in ["fixed", "recursive"]:
        raise ValueError("Invalid chunking strategy")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension
        ) as temp_file:

            temp_file.write(file_content)
            temp_path = temp_file.name

        text = extract_text(temp_path, extension)

        chunks = create_chunks(text, strategy)

        if not chunks:
            raise ValueError("No chunks generated")

        document = Document(
            filename=filename,
            file_type=extension,
            chunk_count=len(chunks),
            chunking_strategy=strategy
        )

        db.add(document)
        db.flush()

        vector_service.store_chunks(
            chunks=chunks,
            document_id=document.id,
            filename=filename
        )

        db.commit()
        db.refresh(document)

        return {
            "document_id": document.id,
            "filename": filename,
            "chunk_count": len(chunks),
            "chunking_strategy": strategy,
            "status": "success"
        }

    except Exception:
        db.rollback()
        raise

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
