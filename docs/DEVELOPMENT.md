# Collaborative development workflow

Use the dedicated AXIOM repository from Phase 0. Each phase ends with a reviewed/tested small commit and a brief status report. Preserve existing changes, do not force-push, and do not deploy until requested and the relevant tests pass.

## Branches and commits

- Default branch: main.
- Use feature branches when work is risky or parallel; merge after validation.
- Prefer commits such as `docs: establish phase 0 baseline`, `feat: scaffold cloud-first API`, `test: validate source URL handling`.
- Keep README's status synchronized with confirmed outcomes. Never mark mocked or untested live integrations as working.

## Planned repository layout

```text
axiom-video-intelligence/
  apps/
    web/
    api/
  supabase/
    migrations/
  docs/
  tests/
  .github/workflows/
  README.md
```

## Gate checks

1. Review phase scope and acceptance criteria.
2. Implement the smallest complete slice.
3. Run format, lint, type checks, unit tests and build (as available).
4. Run live integration tests only with authorized free-tier credentials.
5. Record failures and scope caveats.
6. Commit and push to the authorized repository.
7. For any public deployment, verify access control, quota limits, RLS, secret handling and restart persistence.

## Secrets

Future `.env.example` lists only placeholders. Keep real values in private local files or deployment secret settings. Never commit secrets, downloaded media, actual private transcripts, user data, caches, debug payloads or local model artifacts.

Phase 0 does not create cloud services or store credentials.
