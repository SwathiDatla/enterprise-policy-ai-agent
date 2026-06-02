# Enterprise Policy & Compliance AI Agent

An enterprise-grade AI assistant built using FastAPI, OpenAI, and ChromaDB.

## Features

- PDF Upload
- DOCX Upload
- OpenAI Embeddings
- ChromaDB Vector Storage
- Retrieval-Augmented Generation (RAG)
- Document Question Answering
- Enterprise Knowledge Retrieval

## Tech Stack

- Python
- FastAPI
- OpenAI API
- ChromaDB
- PyPDF
- Python-docx

## Example Workflow

1. Upload enterprise documents
2. Generate embeddings
3. Store vectors in ChromaDB
4. Ask questions
5. Receive AI-generated answers with context retrieval

## Run

```bash
pip install -r requirements.txt
uvicorn main:app --reload

Open:

http://127.0.0.1:8000/docs