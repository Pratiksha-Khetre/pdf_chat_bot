from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import chromadb
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# creates local database
client = chromadb.PersistentClient(path="./chroma_db")

# creates tables like in sql
collection = client.get_or_create_collection(name="Pdf_chatbot")

# connect to Groq
llm_client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# ============================================
# Extract Text
# ============================================

def extract_text_from_pdf(file_path):

    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        text += page.extract_text()

    return text

# ============================================
# Chunking
# ============================================

def chunk_text(text, chunk_size=1000, chunk_overlap=200):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end]

        last_period = chunk.rfind(".")

        if last_period != -1 and last_period > chunk_overlap:

            end = start + last_period + 1

            chunk = text[start:end]

        chunks.append(chunk)

        start = end - chunk_overlap

    return chunks

# ============================================
# Store PDF
# ============================================

def store_pdf(file_path):

    text = extract_text_from_pdf(file_path)

    chunks = chunk_text(text)

    embeddings = embedding_model.encode(chunks)

    for i, chunk in enumerate(chunks):

        collection.add(
            documents=[chunk],
            embeddings=[embeddings[i].tolist()],
            ids=[f"{file_path}_{i}"]
        )

# ============================================
# Ask Question
# ============================================

def ask_question(query):

    query_embedding = embedding_model.encode([query])

    result = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=5
    )

    context = "\n".join(result["documents"][0])

    prompt = f"""
You are a helpful AI assistant.

Use the provided context to answer the user's question.
If answer is not present in context, say so clearly.

Context:
{context}

Question:
{query}

Answer:
"""

    response = llm_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content