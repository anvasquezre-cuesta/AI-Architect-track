# AI/ML Solutions Architect — Assessment

This assessment is **not a coding drill**. As a Solutions Architect you'll design
systems, weigh trade-offs, review other people's work, and explain decisions to
both engineers and executives. So this test measures *judgment and
communication*, not how fast you can type an implementation.

It has three parts. Budget ~3–4 hours total for Parts A and B; Part C is a live
session we schedule.

---

## Part A — Architecture design  (written, ~2 h)

Design a production **Document Intelligence platform**: it ingests scanned PDFs,
extracts person names with their locations, and answers questions about the
documents via RAG. A reference feature spec is in `design-brief.md`.

You are designing for **scale and operation**, not a laptop demo. Deliver:

- **`DESIGN.md`** (≤ 4 pages): a component view and a request sequence for the
  extract and the RAG paths; technology choices **with trade-offs**; how you
  scale to **1000+ PDFs/hour**; failure modes and mitigations; cost drivers;
  security/privacy and governance; and, if you routed between models by query
  complexity, how.
- **2–3 ADRs** (Architecture Decision Records) for the decisions you consider
  most consequential (e.g. vector store choice, OCR vs. native text, sync vs.
  async ingestion, self-host vs. managed LLM). Context → options → decision →
  consequences.
- A one-paragraph **build-vs-buy** recommendation: which parts would you build,
  which would you buy/manage, and why — framed for a client budget owner.

We care about reasoning and clarity far more than diagram tooling. Mermaid,
draw.io, or a photo of a whiteboard are all fine.

## Part B — Reverse code review  (~1–1.5 h)

`review-target/` is a submission from a (fictional) engineer who claims to have
built the extract + RAG service. **Review it as you would a teammate's PR.**

Produce **`REVIEW.md`** with:
- **Findings**, most-severe first, each as `file:line — problem → impact → fix`.
  Cover correctness, architecture, engineering practices, and **anything that
  makes you distrust the submission**.
- A short **architecture critique**: what you'd change structurally and why.
- **Three questions** you'd ask the author before approving.
- A one-line **ship / don't-ship** call with your reasoning.

Do not trust `review-target/SUBMISSION_NOTES.md` — verify against the code. You
do not need to run it (you may), but you should read it closely.

## Part C — Live design session  (scheduled, ~45 min)

We'll whiteboard together: extend your Part-A design under new constraints
(traffic spikes, a new language, a stricter latency/cost target), and walk
through a couple of your Part-B findings. Come ready to defend and revise.

---

## Deliverables

A branch + PR containing `DESIGN.md`, your ADRs, and `REVIEW.md`. That's it — no
implementation required.

## How we evaluate

| Part | Weight | We're looking for |
|---|---|---|
| A — Architecture design | 45% | Systems thinking, real trade-offs, scale/failure/cost reasoning, exec-readable clarity |
| B — Reverse review | 35% | Do you catch the real defects (incl. anything dishonest), separate severe from cosmetic, and give actionable fixes |
| C — Live session | 20% | Can you defend, revise under new constraints, and communicate to both engineers and a C-suite audience |

## Use of AI tools

Allowed and expected — use whatever helps you think. But the deliverables and the
live session must reflect **your** judgment: we will probe your reasoning, and
"the model said so" is not a defense. Note in your submission where AI helped.
