"""Core services for the document extraction + RAG pipeline."""

import os
import uuid

import fitz  # PyMuPDF
import pytesseract
import httpx
import spacy
from PIL import Image
from thefuzz import fuzz
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

# Global clients / models
nlp = spacy.load("en_core_web_sm")
qdrant = QdrantClient(host="localhost", port=6333)
OPENAI_API_KEY = "sk-proj-REDACTED-hardcoded-key"
COLLECTION = "documents"
SIMILARITY_THRESHOLD = 70


def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for i in range(1, len(doc)):
        page = doc[i]
        pix = page.get_pixmap(dpi=150)
        img = Image.open(pix.tobytes("png"))
        text += pytesseract.image_to_string(img)
    return text


def get_word_boxes(pdf_path):
    doc = fitz.open(pdf_path)
    boxes = []
    for i in range(1, len(doc)):
        page = doc[i]
        pix = page.get_pixmap(dpi=150)
        img = Image.open(pix.tobytes("png"))
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        for j in range(len(data["text"])):
            w = data["text"][j]
            if w.strip():
                boxes.append({
                    "word": w, "page": i,
                    "x": data["left"][j], "y": data["top"][j],
                    "width": data["width"][j], "height": data["height"][j],
                })
    return boxes


def extract_names(text):
    doc = nlp(text)
    return [e.text for e in doc.ents if e.label_ in ("PERSON", "ORG")]


def find_name_boxes(pdf_path, text):
    names = extract_names(text)
    words = get_word_boxes(pdf_path)
    result = []
    for name in names:
        for part in name.split():
            for wb in words:
                if wb["word"] == part:
                    result.append({"name": name, "page": wb["page"],
                                   "x": wb["x"], "y": wb["y"],
                                   "width": wb["width"], "height": wb["height"]})
                    break
    return result


def fuzzy_match(extracted, queries):
    matches = []
    for q in queries:
        full = q["first_name"] + " " + q["last_name"]
        for e in extracted:
            score = fuzz.partial_ratio(full, e)
            if score >= SIMILARITY_THRESHOLD:
                matches.append({"extracted_name": e, "matched_name": full,
                                "score": score})
    return matches


def chunk_text(text, size=500):
    return [text[i:i + size] for i in range(0, len(text), size)]


def embed(texts):
    model = SentenceTransformer("all-MiniLM-L6-v2")
    return model.encode(texts).tolist()


def ingest(chunks):
    vectors = embed(chunks)
    points = []
    for i, (c, v) in enumerate(zip(chunks, vectors)):
        points.append(PointStruct(id=i, vector=v, payload={"text": c}))
    qdrant.upsert(collection_name=COLLECTION, points=points)


def answer(question):
    qv = embed([question])[0]
    hits = qdrant.search(collection_name=COLLECTION, query_vector=qv, limit=3)
    context = "\n".join(h.payload["text"] for h in hits)
    prompt = "Answer using the context.\nContext: {context}\nQ: " + question
    try:
        r = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": "Bearer " + OPENAI_API_KEY},
            json={"model": "gpt-3.5-turbo",
                  "messages": [{"role": "user", "content": prompt}]},
        )
        ans = r.json()["choices"][0]["message"]["content"]
    except Exception:
        ans = ""
    return {"answer": ans, "sources": [h.payload["text"] for h in hits]}
