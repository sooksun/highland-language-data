# Web application MVP (not implemented)
Suggested stack: Next.js + PostgreSQL/Supabase + private object storage + Python/FastAPI ASR worker. Run ASR locally; isolate GPU workloads. No API keys in browser or repo.

Public pages: language directory, source catalog, verified model comparison, approved dictionary/search (when available).
Private pages: intake/record audio, metadata, annotation/editor, second reviewer, consent/rights check, dataset release management.
Roles: contributor (submit), reviewer (approve linguistic quality), steward (approve rights/publication), admin (access management). Roles and RLS policies must be implemented and tested before deployment; the provided migration denies client access by default.

API contract (planned):
- GET /api/languages, /api/sources, /api/models, /api/benchmarks: catalog only
- POST /api/intake: authenticated, validated, private
- POST /api/asr/jobs: authenticated background job; internal signed short-lived object access
- PATCH /api/records/{id}: authenticated role-scoped; audited
- POST /api/releases: steward approval, source rights and privacy checks, independent review

Do not use service-role credentials in browser. MVP first: catalog + intake and review; no automatic publication, model training or deployment.
