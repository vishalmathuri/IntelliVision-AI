
# IntelliVision AI

An AI-powered multimodal document intelligence platform built with Python, FastAPI, PostgreSQL, TensorFlow/Keras, NLP, OCR, Retrieval-Augmented Generation (RAG), React and TypeScript.

IntelliVision AI transforms uploaded documents into searchable, structured and actionable information using machine learning, natural language processing and generative AI.

## Project Overview

The platform supports:

- Document upload and validation.
- PDF, DOCX, CSV and image processing.
- OCR and text extraction.
- Natural language processing and named entity recognition.
- Automatic document summarization.
- AI-powered document classification.
- Semantic document indexing.
- Retrieval-Augmented Generation (RAG).
- Document question answering.
- Document intelligence analytics.
- Interactive analytics dashboard.

## Technology Stack

### Backend

- Python 3.11
- FastAPI
- SQLAlchemy 2
- Alembic
- PostgreSQL 16
- pgvector
- TensorFlow
- Keras
- Scikit-learn
- Sentence Transformers
- Ollama
- spaCy
- Pandas
- NumPy
- PyMuPDF
- python-docx
- Tesseract OCR
- OpenCV
- Pytest
- Ruff

### Frontend

- React
- TypeScript
- Vite
- Recharts
- Lucide React

### Infrastructure

- Docker
- Docker Compose
- PostgreSQL
- Git and GitHub

---

# Implemented Features

## Part 1 — Backend Foundation

- FastAPI application architecture.
- Versioned REST API structure.
- Asynchronous PostgreSQL integration.
- SQLAlchemy database models.
- Alembic database migrations.
- Application configuration.
- Structured logging.
- Health-check endpoints.

## Part 2 — Document Ingestion

- Upload PDF, DOCX, CSV and image files.
- File type validation.
- File size validation.
- SHA-256 document hashing.
- Document metadata persistence.
- Document listing.
- Document downloading.
- Document deletion.
- Persistent document storage.

## Part 3 — Document Extraction, OCR and NLP

### Document extraction

- PDF text extraction using PyMuPDF.
- DOCX extraction using python-docx.
- CSV extraction using Pandas.
- Image document processing.

### OCR

- Tesseract OCR integration.
- OpenCV image preprocessing.
- Text extraction from scanned documents.

### NLP

- Text cleaning and normalization.
- Document summarization.
- Named Entity Recognition using spaCy.
- Extracted text and analysis persistence.

## Part 4 — Retrieval-Augmented Generation

- Intelligent text chunking.
- Sentence Transformer embeddings.
- 384-dimensional document embeddings.
- PostgreSQL pgvector integration.
- Semantic similarity search.
- Relevant document chunk retrieval.
- Local LLM integration using Ollama.
- Document-specific question answering.
- Retrieved source context for generated answers.

### RAG API

`POST /api/v1/documents/{document_id}/index`

`POST /api/v1/documents/{document_id}/ask`

## Part 5 — AI Document Classification

TensorFlow/Keras-based document text classification.

### Supported categories

- Resume
- Invoice
- Contract
- Report
- Research Paper
- Other

### Features

- Synthetic training dataset generation.
- Text vectorization.
- Neural network model training.
- Training and validation workflow.
- Model persistence in Keras format.
- Classification probability scores.
- Prediction confidence.
- Model version metadata.
- Classification results persisted in PostgreSQL.
- Existing classification records updated on repeat classification.

### Classification API

`POST /api/v1/documents/{document_id}/classify`

### Important dataset limitation

The initial classification dataset contains synthetic examples for development and pipeline validation. Its evaluation metrics do not establish real-world classification accuracy.

A larger, representative and professionally labelled dataset is required before production use.

## Part 6 — Document Intelligence Analytics

A document analytics backend and interactive React dashboard.

### Analytics APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/analytics/overview` | Platform overview metrics |
| GET | `/api/v1/analytics/categories` | Document category distribution |
| GET | `/api/v1/analytics/processing` | Processing job and document statuses |
| GET | `/api/v1/analytics/uploads?days=30` | Daily upload trends |
| GET | `/api/v1/analytics/file-types` | Document MIME type distribution |

### Analytics features

- Total document count.
- Processed document count.
- Classified document count.
- Processing job statistics.
- Classification category distribution.
- Category percentages.
- Daily upload trends.
- Configurable upload trend period.
- Document status distribution.
- MIME type distribution.
- Empty dataset handling.

The upload trend API supports periods from 7 to 365 days.

Analytics are computed from existing database records. Part 6 does not require a new database migration.

### Frontend dashboard

- React and TypeScript.
- Vite development environment.
- Recharts visualizations.
- Lucide React icons.
- Responsive dashboard layout.
- Document overview metric cards.
- Upload activity line chart.
- Classification distribution chart.
- Processing status visualization.
- File type distribution.
- Document status overview.
- Refresh control.
- Upload trend period selector.
- API error handling.

---

# Project Structure

```text
IntelliVision_AI/
│
├── backend/
│   ├── alembic/
│   │   └── versions/
│   │
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       └── router.py
│   │   │
│   │   ├── core/
│   │   ├── db/
│   │   ├── ml/
│   │   ├── models/
│   │   ├── pipelines/
│   │   │   ├── extraction/
│   │   │   ├── nlp/
│   │   │   └── ocr/
│   │   │
│   │   ├── repositories/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── data/
│   │   └── classification/
│   │
│   ├── storage/
│   │   └── models/
│   │
│   ├── tests/
│   │   └── unit/
│   │
│   ├── alembic.ini
│   ├── pyproject.toml
│   └── uv.lock
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   └── index.css
│   │
│   ├── .env.example
│   ├── package.json
│   └── vite.config.ts
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

# Local Development Setup

## Prerequisites

- Ubuntu/Linux
- Python 3.11+
- uv
- Node.js and npm
- Docker and Docker Compose
- PostgreSQL 16
- Tesseract OCR
- Ollama

## 1. Clone the repository

```bash
git clone https://github.com/vishalmathuri/IntelliVision-AI.git

cd IntelliVision-AI
```

## 2. Configure environment variables

Create your local `.env` file using `.env.example` as a reference.

Configure the PostgreSQL connection URL and other required application settings.

Never commit `.env` or database credentials.

## 3. Start PostgreSQL

From the project root:

```bash
docker compose up -d postgres
```

Verify the container:

```bash
docker compose ps
```

## 4. Install backend dependencies

```bash
cd backend

uv sync --group dev
```

## 5. Apply database migrations

```bash
uv run alembic upgrade head
```

Check the current migration:

```bash
uv run alembic current
```

## 6. Configure Ollama

Ensure Ollama is installed and running.

Pull the configured language model:

```bash
ollama pull llama3.2:3b
```

## 7. Train the document classifier

From the backend directory:

```bash
uv run python -m app.ml.train_classifier
```

The training dataset is stored in:

`backend/data/classification/documents.csv`

Generated model and metadata files are stored in:

`backend/storage/models/`

## 8. Start the backend server

```bash
cd ~/IntelliVision_AI/backend

uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend:

http://localhost:8000

Interactive API documentation:

http://localhost:8000/docs

## 9. Start the frontend

Open another terminal:

```bash
cd ~/IntelliVision_AI/frontend

npm install

npm run dev
```

Frontend:

http://localhost:5173

Configure `VITE_API_BASE_URL` in `frontend/.env` if the backend API uses a different address.

---

# Testing and Code Quality

## Backend tests

```bash
cd ~/IntelliVision_AI/backend

uv run pytest -q
```

## Ruff linting

```bash
uv run ruff check .
```

## Ruff formatting verification

```bash
uv run ruff format --check .
```

## Database migration verification

```bash
uv run alembic current

uv run alembic heads
```

## Frontend production build

```bash
cd ~/IntelliVision_AI/frontend

npm run build
```

---

# Security and Production Considerations

Before public production deployment:

- Implement user authentication and authorization.
- Enforce document ownership and access control.
- Configure production CORS origins.
- Protect document download and deletion endpoints.
- Add API rate limiting.
- Validate upload content and file signatures.
- Use secure secret management.
- Configure database backups.
- Add persistent document storage.
- Monitor API and background processing failures.
- Evaluate the classifier on representative labelled data.
- Optimize model loading and inference.
- Add frontend code splitting and bundle optimization.
- Configure HTTPS and production deployment infrastructure.

---

# Future Development

Potential future improvements include:

- User authentication and role-based access control.
- Multi-user document workspaces.
- Advanced document search.
- Background processing queues.
- Improved classification datasets and model evaluation.
- Model monitoring and retraining workflows.
- Advanced analytics and reporting.
- Cloud deployment.
- CI/CD automation.
- Production observability and monitoring.

---

# Author

**Vishal Mathuri**

GitHub: https://github.com/vishalmathuri

LinkedIn: https://linkedin.com/in/vishal-mathuri

Portfolio: https://vishal-website-beta.vercel.app

---

# License

This project is developed as a portfolio and software engineering project.
