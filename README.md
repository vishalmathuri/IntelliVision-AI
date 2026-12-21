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
