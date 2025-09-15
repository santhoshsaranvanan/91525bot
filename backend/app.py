from fastapi import FastAPI, UploadFile
from fastapi import File
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict
from pydantic import BaseModel
from backend.utils.file_loader import load_file

from backend.utils.pdf_processing import get_pdf_text, get_character_chunks
from backend.utils.chroma_db import save_to_chroma, search_similar_chunks
from backend.utils.prompt import generate_prompt
from backend.utils.llm import call_gemini
from backend.utils.cache import get_cached_response, set_cached_response

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload_files")
async def upload_files(files: List[UploadFile]=File(...)):
    all_text = ""

    for f in files:
        content = load_file(f.file, f.filename)  # works now
        all_text += "\n\n" + content

    # ✅ Chunk & Save in VectorDB
    chunks = get_character_chunks(all_text)
    save_to_chroma(chunks)

    return {"status": f"{len(files)} files processed"}



# ✅ Define request body with Pydantic
class QueryRequest(BaseModel):
    question: str
    chat_history: List[Dict]


@app.post("/query")
async def query_chat(req: QueryRequest):
    cached = get_cached_response(req.question, str(req.chat_history))
    if cached:
         return {"response": cached["response"], "cached": True}


    chunks = search_similar_chunks(req.question, k=3)
    context = "\n\n".join(chunks)
    prompt = generate_prompt(
        "\n".join([m["content"] for m in req.chat_history]),
        context,
        req.question
    )
    response =await  call_gemini(prompt)
    result = {"response": response, "cached": False}
    set_cached_response(req.question, str(req.chat_history), result)
    return result
