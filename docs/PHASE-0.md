# Phase 0 — Product requirements and MVP acceptance

**Baseline:** 17 December 2026
**Product:** AXIOM — Video Knowledge Intelligence
**Scope:** Personal portfolio / non-commercial demonstrator, initially private access even if the source repository is public.
**Budget:** INR 0 paid recurring services; stop rather than silently upgrade.
**Status:** Planning approved for repository initialization. Live provider preflight and implementation pending.

## Problem and purpose

A learner should be able to find the moment a video explains a concept, rather than manually watching an entire video. AXIOM will develop an independent timestamp-aware RAG pipeline and a clean web UI around that experience.

## Prioritized scope

### Must have (v0.1)

- Validate canonical YouTube video IDs/URLs and obtain official metadata.
- Ingest permitted public video evidence via a supported hosted video model; import user-authorized SRT/VTT/JSON captions if unavailable.
- Keep source type, title, video ID, source timestamp or approximate model-estimated time range, and text per evidence unit.
- Persist validated evidence, chunks, embeddings and ingestion status to Supabase.
- Query embeddings through a hosted API, perform PostgreSQL full-text search and vector similarity, and fuse ranks.
- Generate a bounded answer from retrieved evidence through Groq. Return no-evidence or extractive mode if appropriate.
- Verify citation IDs belong to retrieved passages; reject invented IDs, and allow users to inspect exact source evidence.
- Present a minimal UI for importing, searching, asking and viewing citations. Distinguish actual captions from model-generated notes.
- Enforce authorization, global quotas, input-size limits and server-side secret handling before deploying network-accessible endpoints.

### Defer until MVP passes

- Multi-video/playlist ingest, durable asynchronous scheduling, robust cancellation and retry UX.
- Synchronized embedded player, multiple collections, rich notes and chapter tools.
- Speech-to-text for permitted user uploads.
- End-user account polish, advanced observability, reranking and multilingual evaluation.

### Not in scope

- Local inference, model weights or GPU dependency.
- Paid APIs, paid hosting, credit-card-dependent automatic overage plans or automated paid upgrades.
- Arbitrary mass scraping, account/proxy rotation, access-control evasion, full-video archival or redistribution.
- Agent swarms, chat personas, voice avatars, unrelated tool suites, mandatory LangChain/LangGraph abstractions.

## First vertical slice

Use one short authorized sample video (target under 10 min) or actual authorized caption file. Preflight provider keys and quotas. Persist metadata and chunks, index them, ask a relevant question, and show source links. Validate with a human against the video. Regenerating an identical source must not create duplicate rows or consume unnecessary indexing quota.

### Acceptance tests

| ID | Test | Pass condition |
|---|---|---|
| A01 | Valid URL | Extract correct video ID, normalize URL |
| A02 | Invalid URL | Reject non-YouTube host, malformed identifier, local addresses |
| A03 | Metadata | Correct title/duration from authorized API, or explicit error |
| A04 | Caption parsing | Valid cues preserve start/end and source text, including Unicode |
| A05 | Model notes | Timestamp estimates are bounded and labeled; never claim verbatim transcription |
| A06 | Persistence | Restart backend and retain the same indexed video and evidence |
| A07 | Dedup | Re-import same authorized source and version without duplicate chunks |
| A08 | Embeddings | Hosted API generates expected finite dimension; validation errors handled |
| A09 | Retrieval | At least 8 of 10 curated in-scope questions have expected evidence in top 5; measure before claim |
| A10 | Unsupported question | Return insufficient evidence on all 5 curated unrelated questions |
| A11 | Citation | Every emitted citation ID belongs to retrieved evidence, and URL encodes correct video ID/time; estimated times labeled |
| A12 | Provider unavailable | Clear error or extractive fallback; no paid fallback / fake answer |
| A13 | Quota | Per-user and global caps block provider calls when budget exhausted |
| A14 | Secret handling | No credential in frontend, Git history, logs, errors or build artifacts |
| A15 | Isolation | A user cannot query/delete another user's indexed sources |
| A16 | UI | Ingest, ask, inspect source passage, navigate timestamp at mobile and desktop widths |
| A17 | Deployment | Free-tier backend/frontend URLs respond; persistent cloud data survives cold start |

Passing mock tests confirms code behavior, not live provider behavior. A04/A08/A09/A10/A11 and the network integrations require separately recorded end-to-end checks using genuine authorized evidence.

## Budget and quotas

Initial provisional limits: one active ingestion per user, 10 minutes per video, 3 imports/day/user, 20 Q&A calls/day/user, a small global daily cap (start with 5 imports and 40 answers, lower if provider/account quota demands it). Count calls before network execution; atomic database updates prevent concurrent quota overruns. Failed calls may consume provider quota, so never refund automatically. Limit retrieval to 5-8 passages, cap context/output tokens and bound retries. No paid fallback.

Only use confirmed free plans; avoid storing binary audio/video on the database. No billing changes, account creation, deployment or secret provisioning in Phase 0.

## Risk register

| Risk | Impact | Mitigation |
|---|---|---|
| Provider free limits or models change | High | Configure model IDs; preflight available models and account quotas, disable unavailable adapter |
| Unsupported YouTube link | High | Official metadata plus authorized captions fallback, no evasion |
| Model-generated time estimates | High | Label approximate times, verify against source before calling them precise |
| Free Render cold start | Medium | Clear warm-up UI; bounded request timeouts; use durable database instead of disk |
| Supabase pause/disk limit | Medium | Data export, explicit storage checks, restore manually when needed |
| Prompt injection in video | High | Treat evidence as untrusted data, constrained answer schema, no tools/actions in answer model |
| Public API abuse | High | Auth or password-restricted demo, transactional per-user/global rate limits, no anonymous ingestion |
| Provider processing of content | High | Explain third-party processing; avoid sensitive/private content on free APIs |
| Inaccurate answers despite citations | High | Abstain on missing evidence, inspect excerpts, curated evaluation and honest caveats |
| Cross-user data leak | High | Row-level security, owner-scoped queries and adversarial tests |

## Go/no-go for Phase 1

Scope and decisions documented. Start project scaffold without keys; unit tests use explicit fixtures/stubs. Before real-provider ingestion, verify free-account availability and the permitted sample video. Do not claim live RAG until the real end-to-end run passes.
