# AXIOM

**Video knowledge, down to the second.**

AXIOM is a planned cloud-first video intelligence and retrieval-augmented generation (RAG) project. Its goal is to turn authorized video content into searchable, timestamp-aware knowledge and return answers with traceable evidence.

> Status: Phase 0 — requirements and architecture baseline. The working MVP is not implemented or deployed in this repository yet.

## Core experience

1. Import a supported public YouTube URL or an authorized caption file.
2. Extract and validate timestamped evidence.
3. Index passages using hosted embeddings and a persistent database.
4. Search or ask a question.
5. Inspect source passages and jump to the corresponding video timestamp.

## Planned architecture

```mermaid
flowchart TD
 U[React workspace on Vercel] --> API[FastAPI on Render]
 API --> I[Ingestion and validation]
 I --> M[YouTube metadata / authorized captions / Gemini video analysis]
 M --> C[Timestamp-aware evidence chunks]
 C --> E[Hosted embedding API]
 E --> DB[(Supabase Postgres + pgvector)]
 API --> R[Hybrid retrieval]
 R --> DB
 R --> L[Groq hosted LLM]
 L --> A[Cited answer and evidence]
 A --> U
```

The initial MVP uses cloud APIs only, no model downloads or GPU. The target is **zero paid services**, with hard application quotas and graceful degradation. Free-plan terms and model availability can change; real provider access must pass preflight before proceeding.

## Planned stack

| Component | Choice |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Storage and search | Supabase PostgreSQL, pgvector, full-text search |
| Video understanding | Eligible free-tier Gemini model (preflight required) |
| Text embeddings | Hosted Gemini embedding API |
| Answer generation | Groq GPT-OSS 20B (configurable, preflight required) |
| Optional speech recognition | Groq Whisper |
| Deployment | Vercel Hobby frontend; Render Free backend |
| Source control | GitHub |

## Roadmap

| Phase | Objective | State |
|---|---|---|
| 0 | Scope, technical decisions, risk register and MVP gate | Complete — planning baseline |
| 1 | Monorepo skeleton, backend, frontend, CI and env schema | Next |
| 2 | Live ingestion and evidence validation | Planned |
| 3 | Cloud RAG pipeline + minimal UI | Planned |
| 4 | End-to-end MVP acceptance test | Planned |
| 5 | Polished UI and video player | Planned |
| 6 | Playlist and collection intelligence | Planned |
| 7 | Retrieval refinement and evaluation | Planned |
| 8 | Optional learning enhancements, if justified | Planned |
| 9 | Access controls and quota enforcement | Planned |
| 10 | Reliability and performance | Planned |
| 11 | Zero-cost deployment and live validation | Planned |
| 12 | Final audit, documentation and polish | Planned |

Security and cost controls begin in Phase 1; phase 9 is the hardening audit, not the first time these controls are implemented.

## Project documents

- [Requirements and MVP acceptance criteria](docs/PHASE-0.md)
- [Architecture decision record](docs/ARCHITECTURE.md)
- [Development and commit workflow](docs/DEVELOPMENT.md)

## Responsible video use

Only process video sources the user is permitted to use. Source availability is not guaranteed; the official YouTube captions API requires appropriate permission. Do not bypass restricted access or redistribute third-party media and transcripts. Model-produced notes are clearly distinguished from actual captions.

The project is independent of its inspiration, the lecture-RAG example in [padho_with_pratyush_Ai_Enginner](https://github.com/perryvegehan/padho_with_pratyush_Ai_Enginner). No original transcripts, proprietary assets or source code are included here.
