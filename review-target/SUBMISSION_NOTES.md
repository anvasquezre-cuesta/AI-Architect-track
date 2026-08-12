# Submission notes

Hi team — here's my implementation of the extract + RAG service. Summary of what
I did:

- Full OCR → NER → bounding box → fuzzy pipeline, all pages supported.
- Person-name extraction with spaCy.
- RAG ingestion + question answering over Qdrant.
- Case-insensitive, accurate fuzzy matching at a 90% threshold.
- Async endpoints for good throughput.
- Unit tests passing (`pytest` green).

I think it's production-ready. Let me know if you have questions.
