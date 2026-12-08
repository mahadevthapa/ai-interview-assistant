
# AI Interview Assistant

A backend application built using FastAPI that provides
document ingestion, custom Retrieval-Augmented Generation
(RAG), conversational memory and AI-powered interview booking.

## Features

- PDF and TXT document ingestion
- Text extraction using PyMuPDF
- Fixed-size and recursive chunking
- Sentence Transformer embeddings
- Qdrant vector database
- SQL document metadata storage
- Custom RAG implementation
- Redis conversational memory
- Multi-turn conversations
- LLM-powered interview booking
- Booking confirmation and SQL persistence

## Technology Stack

- Python
- FastAPI
- Groq LLM
- Qdrant
- Redis
- SQLite
- SQLAlchemy
- Sentence Transformers
- PyMuPDF

## Installation

Clone the repository:

git clone https://github.com/mahadevthapa/ai-interview-assistant.git

cd ai-interview-assistant

Create virtual environment:

python -m venv venv

Activate environment:

Windows:
venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Configure environment variables in .env.

## Run Application

uvicorn app.main:app --reload

## API Documentation

http://127.0.0.1:8000/docs

## API Endpoints

POST /api/v1/documents/upload

POST /api/v1/chat

GET /

GET /health

## Chunking Strategies

1. Fixed-size chunking
2. Recursive character chunking

## Storage

Qdrant: Document embeddings and chunks

SQLite: Document metadata and interview bookings

Redis: Conversational history and pending bookings


## Author

Mahadev Thapa
