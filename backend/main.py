import os
from fastapi import FastAPI, UploadFile, File
from rag_engine import store_document, answer_question

app = FastAPI(title="Enterprise Policy & Compliance AI Agent")

UPLOAD_FOLDER = "uploaded_docs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.get("/")
def home():
    return {
        "message": "Enterprise Policy & Compliance AI Agent is running"
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    try:
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)

        with open(file_path, "wb") as f:
            f.write(await file.read())

        chunks_created = store_document(file_path, file.filename)

        return {
            "message": "Document uploaded and indexed successfully",
            "filename": file.filename,
            "chunks_created": chunks_created
        }

    except Exception as e:
        return {
            "error": str(e)
        }


@app.get("/ask")
def ask_question(query: str):
    result = answer_question(query)

    return {
        "question": query,
        "answer": result["answer"],
        "sources": result["sources"]
    }