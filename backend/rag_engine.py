import os
from dotenv import load_dotenv
from pypdf import PdfReader
from docx import Document
from openai import OpenAI
import chromadb


load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

chroma_client = chromadb.PersistentClient(path=",/chroma_db")
collection = chroma_client.get_or_create_collection(name="enterprise_docs")

def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    text = ""

    for page in reader .pages:
        page_text = page.extract.text()
        if page_text:
            text += page_text + "\n"

    return text

def extract_text_from_docx(file_path: str) -> str:
    doc = Document(file_path)
    text = ""

    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"

    return text

def chunk_text(text: str, chunk_size: int = 800):
    words = text.split()
    chunks=[]

    for i in range(0, len(words), chunk_size):
        chunks.append(" ".join(words[i:i + chunk_size]))

    return chunks

def get_embedding(text:str):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

def store_document(file_path: str, filename: str):
    if filename.lower().endswith(".pdf"):
        text = extract_text_from_pdf(file_path)
    elif filename.lower().endswith(".docx"):
        text = extract_text_from_docx(file_path)
    else:
        raise ValueError("Only PDF and DOCX files are supported.")
    
    chunks = chunk_text(text)

    for index, chunk in enumerate(chunks):
        embedding = get_embedding(chunk)

        collection.add(
            ids=[f"{filename}_{index}"],
            embeddings=[embedding],
            documents=[chunk],
            metadatas=[{"source": filename}]
        )

    return len(chunks)

def search_documents(query: str, n_results: int = 3):
    query_embedding = get_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )

    return results["documents"][0]

def answer_question(query: str):
    relevant_chunks = search_documents(query)

    context = "\n\n".join(relevant_chunks)

    prompt = f"""
You are an enterprise compliance AI assistant.
Answer the user's quetsion using only the provided document context.
If the answer is not found, say you could not find enough information.

context:
{context}

Question:
{query}
"""
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful enterprise AI assistant."},
            {"role": "user", "content": prompt}
        ]
    )

    return{
        "answer": response.choices[0].message.content,
        "sources": relevant_chunks
    }
    
