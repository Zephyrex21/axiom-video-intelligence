# Architecture decisions

## ADR-001 — Hosted inference only

Accepted. No PyTorch, sentence-transformers, local Whisper models or GPUs are required. Use hosted Gemini video/embedding and Groq text/optional speech APIs. Actual free eligible model names are verified with the account during Phase 2; configure them through server environment variables.

## ADR-002 — Durable relational storage with vector search

Accepted. Use Supabase Postgres and pgvector for metadata, evidence, vector search, quota counters and later job state. PostgreSQL full-text search combines with cosine similarity via reciprocal rank fusion. Do not store persistent state on Render's ephemeral filesystem. Use same embedding model/version/dimensions for query and document vectors. Proposed dimension 768 where supported, benchmark before freezing.

## ADR-003 — Evidence-first RAG

Accepted. Native captions and model-generated notes are separate evidence types. Timestamps from supplied captions are source timestamps; model estimates are approximate. Store evidence provenance and source version, and retain a stable chunk identifier. Enforce structured answer/citation response and validate all source IDs server-side. Missing evidence = abstention.

## ADR-004 — Minimal deployable application

Accepted. React/Vite/TypeScript frontend + FastAPI API, initially a single backend service. Avoid adding task brokers, microservices or separate vector databases before they are justified. Background tasks must not be presented as durable until persisted jobs exist. No live public ingest without access control and global budget guards.

## ADR-005 — Free-tier fail-closed behavior

Accepted. Paid resources are not an acceptable fallback. Daily request limits, input caps, transient retry bounds, and quota detection reside server-side. Budget settings can be lowered; model unavailable or quota exhausted leads to actionable errors or lexical/extractive search, never silent fabricated results. Cloud free-tier availability is not an SLA.

## Planned interfaces

| Endpoint | Purpose |
|---|---|
| GET /health/live | Process liveness (no billable calls) |
| GET /health/ready | Configuration and database availability (no inference) |
| POST /v1/sources | Authorized source ingest |
| GET /v1/sources | List owner's sources |
| GET /v1/sources/{id} | View source metadata and evidence |
| DELETE /v1/sources/{id} | Delete source and associated evidence/index |
| POST /v1/search | Return ranked timestamped evidence |
| POST /v1/ask | Produce grounded answer, evidence and citations |

## Proposed schema

- profiles: authenticated owner, quota settings.
- sources: owner, video ID, source kind/version, metadata, status.
- evidence: owner/source reference, start/end seconds, timestamp accuracy, text, provenance.
- chunks: source and evidence mapping, normalized text, stable hash, embedding, model version.
- usage_daily: owner + date + provider operation; global transactional counters.
- jobs: durable job status in a later phase; no claim of background durability until implemented.

Owner-scoped unique keys and foreign keys; validate raw metadata before storage. For cross-user isolation prefer request-scoped auth and database RLS. Service role is server-only, with explicit owner predicates for administrative operations.

## Official reference pages

Review these again before implementation/deployment because prices, models and quotas can change:

- [Gemini video understanding](https://ai.google.dev/gemini-api/docs/video-understanding)
- [Gemini embeddings](https://ai.google.dev/gemini-api/docs/embeddings)
- [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing)
- [Groq rate limits](https://console.groq.com/docs/rate-limits)
- [Groq speech-to-text](https://console.groq.com/docs/speech-to-text)
- [YouTube Data API](https://developers.google.com/youtube/v3)
- [YouTube caption download permissions](https://developers.google.com/youtube/v3/docs/captions/download)
- [Supabase pricing](https://supabase.com/pricing)
- [Supabase hybrid search](https://supabase.com/docs/guides/ai/hybrid-search)
- [Render free hosting](https://render.com/docs/free)
- [Vercel Hobby](https://vercel.com/docs/plans/hobby)
