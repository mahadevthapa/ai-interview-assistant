
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.document import DocumentUploadResponse
from app.services.document_service import ingest_document


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Document Ingestion"]
)


@router.post(
    "/upload",
    response_model=DocumentUploadResponse
)
def upload_document(
    file: UploadFile = File(...),
    strategy: str = Form("recursive"),
    db: Session = Depends(get_db)
):

    try:
        content = file.file.read()

        result = ingest_document(
            file_content=content,
            filename=file.filename or "document",
            strategy=strategy,
            db=db
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed"
        ) from error
