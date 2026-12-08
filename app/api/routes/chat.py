
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.booking_service import booking_service
from app.services.memory_service import memory_service
from app.services.rag_service import rag_service


router = APIRouter(
    prefix="/api/v1",
    tags=["Conversational RAG"]
)


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    try:
        session_id = request.session_id
        message = request.message.strip()

        # Get previous conversation before saving the current message.
        
        history = memory_service.get_history(session_id)

        # Save current user message.
        memory_service.save_message(
            session_id,
            "user",
            message
        )

        # Check interview booking intent.
        booking_response = booking_service.process_booking(
            session_id=session_id,
            message=message,
            db=db
        )

        if booking_response:
            answer = booking_response

        else:
            # Run custom RAG.
            answer = rag_service.generate_answer(
                question=message,
                history=history
            )

        # Save assistant response.
        memory_service.save_message(
            session_id,
            "assistant",
            answer
        )

        return ChatResponse(
            session_id=session_id,
            response=answer
        )

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Chat processing failed"
        ) from error
