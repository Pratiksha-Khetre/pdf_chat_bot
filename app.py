from fastapi import FastAPI, UploadFile, File
from rag import ask_question, store_pdf
import shutil   # Used to copy uploaded file locally.
import os


app = FastAPI()

@app.post("/upload-pdf")

# File(...) ->  this input must come as a file upload.
async def upload_file(file : UploadFile = File(...)):

    file_path = f"uploaded_pdfs/{file.filename}"
    os.makedirs("uploaded_pdfs", exist_ok=True)

    with open(file_path , "wb") as buffer:
        shutil.copyfileobj(file.file , buffer)

    store_pdf(file_path) 

    return {
        "message": "PDF uploaded successfully"
    }

@app.post("/ask-question")

async def ask(query : str):

    answer = ask_question(query)

    return{
        "question" : query,
        "answer" : answer
    }