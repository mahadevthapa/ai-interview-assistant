
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.documents import router as document_router
from app.api.routes.chat import router as chat_router
from app.db.database import Base, engine
from app.models.database_models import Document, InterviewBooking


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Interview Assistant",
    description=(
        "Document ingestion, custom conversational RAG "
        "and AI-powered interview booking."
    ),
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(document_router)
app.include_router(chat_router)


@app.get("/")
def home():
    return {
        "message": "AI Interview Assistant API is running",
        "docs": "/docs"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
