"""FastAPI app for the extraction + RAG service."""

import json
import tempfile

from fastapi import FastAPI, File, Form, UploadFile

from app import services

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/extract")
async def extract(pdf_file: UploadFile = File(...), names: str = Form(...)):
    content = await pdf_file.read()
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    tmp.write(content)
    tmp.close()

    text = services.extract_text_from_pdf(tmp.name)
    boxes = services.find_name_boxes(tmp.name, text)
    queries = json.loads(names)
    matches = services.fuzzy_match([b["name"] for b in boxes], queries)

    return {
        "extracted_names": [
            {"name": b["name"], "bounding_box": {
                "page_number": b["page"], "x": b["x"], "y": b["y"],
                "width": b["width"], "height": b["height"]}}
            for b in boxes
        ],
        "fuzzy_matches": matches,
    }


@app.post("/api/ingest")
async def ingest(pdf_file: UploadFile = File(...)):
    content = await pdf_file.read()
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    tmp.write(content)
    tmp.close()
    text = services.extract_text_from_pdf(tmp.name)
    chunks = services.chunk_text(text)
    services.ingest(chunks)
    return {"status": "success", "chunks_stored": len(chunks)}


@app.post("/api/ask")
async def ask(question: str = Form(...)):
    return services.answer(question)
