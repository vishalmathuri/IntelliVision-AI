# IntelliVision AI

An AI-powered document intelligence platform built with Python, FastAPI, PostgreSQL, NLP, and machine learning.

## Project Overview

IntelliVision AI aims to upload, extract, process, analyze, and understand documents through an intelligent document-processing platform.

## Technology Stack

- Python 3.11+
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- PyMuPDF
- python-docx
- Pandas
- Tesseract OCR
- OpenCV
- spaCy
- React and TypeScript
- Docker

## Implemented Features

### Part 1 — Backend Foundation
- FastAPI application
- PostgreSQL integration
- Async SQLAlchemy
- Alembic migrations
- Document and processing-job models
- Health-check endpoints

### Part 2 — Document Ingestion
- PDF, DOCX, CSV, and image uploads
- File validation
- SHA-256 hashing
- Upload size validation
- Document listing and details
- Document download and deletion
- Automated tests

### Project Roadmap

- Part 3: Document extraction, OCR, and NLP.
- Part 4: Advanced AI/ML, embeddings, and RAG.
- Part 5: Frontend dashboard and analytics.
- Part 6: Deployment and production readiness.

## Local Setup

### 1. Start PostgreSQL

    docker compose up -d

### 2. Configure environment

    cp .env.example .env

Update the database password in `.env` to match your Docker Compose configuration.

### 3. Install backend dependencies

    cd backend
    uv sync --group dev

### 4. Run migrations

    uv run alembic upgrade head

### 5. Start the API

    uv run fastapi dev app/main.py

API documentation: http://127.0.0.1:8000/docs

### 6. Run tests

    uv run pytest -v

### 7. Run lint checks

    uv run ruff check .

## Repository Structure

- backend/ — FastAPI backend, models, migrations, and tests
- frontend/ — Frontend application
- docs/ — Project documentation
- infrastructure/ — Infrastructure configuration
- sample_uploads/ — Sample documents for testing
- scripts/ — Utility scripts
- storage/ — Document storage directories

## Security

Never commit `.env`, passwords, API keys, or private credentials.

## Author

Vishal Mathuri

GitHub: https://github.com/vishalmathuri

LinkedIn: https://linkedin.com/in/vishal-mathuri

## Part 3 — Document Extraction, OCR and NLP

Implemented a document-processing pipeline supporting:

- PDF text extraction using PyMuPDF.
- OCR for scanned PDF pages and images using Tesseract.
- Image preprocessing using OpenCV.
- DOCX paragraph and table extraction.
- CSV extraction using Pandas.
- Text cleaning and normalization.
- Extractive text summarization.
- Named Entity Recognition (NER) using spaCy.
- Persistent analysis results using PostgreSQL and SQLAlchemy.
- Asynchronous document processing using FastAPI.

### Analysis API

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/documents/{document_id}/process` | Process a document |
| GET | `/api/v1/documents/{document_id}/analysis` | Retrieve document analysis |
| GET | `/api/v1/documents/{document_id}/text` | Retrieve extracted text |

### Analysis output

The pipeline provides extracted text, summary, named entities, extraction method, page count, word count and character count.

Analysis results are persisted in the `document_analyses` PostgreSQL table.

### Validation

- Ruff linting and formatting.
- 24 automated tests passed.
- Alembic migration: `e09413fbc87a`.



## Part 4 — Retrieval-Augmented Generation (RAG)

IntelliVision AI supports document-specific question answering using
local embeddings, PostgreSQL pgvector, semantic retrieval, and Ollama.

### RAG architecture

1. Extracted document text is divided into overlapping chunks.
2. Sentence Transformers generates 384-dimensional embeddings.
3. Chunk text and embeddings are stored in PostgreSQL using pgvector.
4. A user's question is converted into an embedding.
5. PostgreSQL retrieves the most relevant chunks using cosine similarity.
6. Ollama generates an answer using the retrieved context.
7. The API returns the answer and its source chunks.

### Technologies

- Sentence Transformers
- all-MiniLM-L6-v2
- PostgreSQL 16
- pgvector
- Ollama
- FastAPI
- SQLAlchemy
- Alembic

### RAG setup

Install dependencies:

```bash
cd backend
uv sync
```

Start PostgreSQL:

```bash
cd ..
docker compose up -d
```

Install and download the Ollama model:

```bash
ollama pull llama3.2:3b
```

Run database migrations:

```bash
cd backend
uv run alembic upgrade head
```

Start the backend:

```bash
uv run uvicorn app.main:app --reload
```

### Document question-answering workflow

1. Upload a document.
2. Process the document.
3. Index the document.
4. Ask questions about its content.

Index endpoint:

`POST /api/v1/documents/{document_id}/index`

Question endpoint:

`POST /api/v1/documents/{document_id}/ask`

Example request:

```json
{
  "question": "What are the main challenges discussed in this document?",
  "top_k": 5
}
```

The answer includes the retrieved source chunks and similarity scores.

### Notes

- The embedding model is downloaded on first use.
- Ollama runs locally and does not require a paid LLM API key.
- Re-indexing replaces the previous chunks for that document.
- Deleting a document cascades to its indexed chunks.


## AI Document Classification

IntelliVision AI includes a TensorFlow/Keras text-classification pipeline
for categorizing processed documents into six categories:

- Resume
- Invoice
- Contract
- Report
- Research Paper
- Other

### Training

From the backend directory:

```bash
uv run python data/classification/create_dataset.py
uv run python -m app.ml.train_classifier