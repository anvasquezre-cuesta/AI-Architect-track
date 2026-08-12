# Part A — Reference feature spec (design target)

Design a platform that provides these capabilities. You are architecting it, not
building it — but your design should be concrete enough that an engineering team
could execute from it.

## Why this exists (the problem)

The client processes large volumes of scanned documents (contracts, KYC forms,
filings) that mention people. For **compliance**, it isn't enough to know *that*
a name appears — a reviewer has to be able to **find it on the page** and
**double-check that specific name against other records** (an ID, a sanctions
list, an internal system). A name with no location is not auditable. So the
extract capability must return each person's name **with exactly where it sits
on the page** (page number + bounding box); that location is what makes a match
verifiable. Let this drive your priorities — accuracy, auditability, traceability
of *which document/page/model produced a given result*, and data handling for
PII all matter more here than raw throughput bragging rights.

## Capabilities

1. **Extract** — given a scanned PDF and a list of `{first_name, last_name}`:
   OCR the document, extract **person** names, locate each name's **bounding box**
   (per page, in PDF coordinate space), and fuzzy-match extracted names against
   the provided list. Return names, boxes, and matches.
2. **Ingest** — given a PDF: OCR → chunk → embed → store in a vector database
   for later retrieval.
3. **Ask** — given a question: retrieve relevant chunks and answer with an LLM,
   grounded in the retrieved context, returning the answer and its sources.
4. **Health** — a liveness/readiness signal for orchestration.

## Constraints to design against

- **Throughput:** steady state 1000+ PDFs/hour, with bursts to ~5×. Documents
  range from 1 to ~200 pages; some are large scans.
- **Latency:** `ask` should feel interactive (target p95 < a few seconds);
  `ingest` may be async/batch.
- **Reliability:** external dependencies (OCR, embedding model, vector DB, LLM
  provider) will fail or throttle — the platform must degrade gracefully.
- **Cost:** OCR and LLM calls dominate. Show you understand the cost levers.
- **Multi-language:** English today; Spanish and mixed-language documents next
  quarter. Design so that's a configuration change, not a rewrite.
- **Security/privacy:** documents may contain PII. Consider data handling,
  tenancy isolation, secrets, and auditability.
- **Operability:** the client will **own and run this**. Observability, model/
  prompt versioning, and a safe deploy/rollback story matter.

## Deliberately open questions (take a position and justify it)

- OCR always, or detect and use a native text layer when present?
- One synchronous pipeline vs. a queue/worker architecture for ingestion?
- Managed LLM/vector services vs. self-hosted — under what conditions does your
  answer flip?
- How do you keep embeddings and their index consistent when you change the
  embedding model?
- How would you route between a cheap/fast model and a strong/expensive one
  based on query complexity?

You will not have every number you'd want. State your assumptions and design
around them — that itself is signal.
