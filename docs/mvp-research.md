# Highland Language Data — research-informed MVP / v0.3
Date: 15 December 2026. Research and software pilot; not an ethics approval, production launch or empirical evidence of learning gains.

## Research synthesis and design decisions
| Evidence | Applied design | Limit |
|---|---|---|
| Bird, Hanke, Adams & Lee (2014), Aikuma, https://aclanthology.org/W14-2201/ | Record short speech; separate transcription and human translation; let different people contribute | Phrase-aligned audio and offline sync deferred |
| Mozilla Common Voice contribution and guidelines, https://common-voice.github.io/common-voice-docs/en/contribute/ | Mobile recording and independent listening/validation; accept accents | Two independent approvals adopted for this pilot, not proof of correctness |
| Living Dictionaries, https://livingdictionaries.app/faq | Searchable word/phrase + translation + audio; use web on phones | ASJP reference is not community-verified orthography |
| FirstVoices community ownership, https://firstvoices.atlassian.net/wiki/spaces/FIR1/pages/1704799 | Private-by-default, permission before external release | No public export in MVP |
| CARE, https://www.gida-global.org/careprinciples | Community steward, collective benefit, separate rights, withdrawal | Formal community agreement still needed |
| MDN getUserMedia, https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia | HTTPS + explicit mic permission, fallback file upload | iOS/Android acceptance tests pending |

### Research questions
1. Can teachers and adult community members contribute useful voice/text/translation records using mobile phones with low training burden?
2. Does independent review improve accuracy, provenance and permission completeness?
3. What is the actual accuracy/latency baseline of OmniASR on local language varieties, and what are priority data gaps?

### Design-based research: 4–6 week pilot proposal
- Week 1: community workshop; agree language/dialect names, writing systems, steward roles, retention/withdrawal process, accessibility and consent materials. Recruit adult volunteers only, 5–10 speakers and 2–3 reviewers per language (proposed).
- Weeks 2–3: 10–30 short clips per adult plus word/phrase entries. Start with daily life, school vocabulary and natural speech; no identifying or sacred stories. Test HTTPS on real iOS/Android and poor Wi-Fi; have facilitators assist adults who prefer oral workflows.
- Week 4: review translations and audio; double review on same version, review disagreement and resubmission. Interview contributors and reviewers.
- Weeks 5–6: compare pilot usability and data quality, revise app, conduct separate ASR benchmark on explicitly authorized voices and speaker-disjoint holdout. Do not infer AI readiness solely from quantity.

### Proposed measures, not results
- Task completion ≥85% (successful recording and submission / attempted sessions).
- Median submission time ≤3 minutes for short clips; collect actual baseline before adopting.
- ≥95% records have language, dialect, domain and consent metadata.
- At least two different independent reviewers approve each accepted record version; report disagreement and outstanding queue.
- Owner withdrawals blocked from listening/review immediately (automated access test); measure steward follow-up for deletion/retention.
- SUS or short accessible usability interviews; no outcome claims until data collected.
- For speech: CER, domain and dialect, speaker-disjoint evaluation, RTF, VRAM; report separately for model and human collection.
- For text: bilingual review of meaning and orthography; no unsupervised AI translation accuracy claim.

## Scope & implementation
Private pilot uses FastAPI + SQLite and private local filesystem to reduce operational complexity on CNPP server. PostgreSQL/Supabase migration remains future plan; do not deploy two database models expecting automatic sync. No default credentials. CLI creates adult participant accounts with scoped languages and role. Contributor can submit own data, optional training intention, correct records and withdraw. Authorized reviewer sees assigned-language nonwithdrawn records; cannot approve own or count twice. A request for revision requires a note; resubmission resets review version. The reference list is read-only; review doesn't train anything or publish data. Human translation is collected in dedicated text field. No automatic AI translation or ASR inference in this release.

## Next engineering gates before real collection
- Have community steward and responsible institution approve adult consent wording, privacy notice, retention and withdrawal/deletion process; consult appropriate ethics/privacy specialists. Adult self-attestation is not proof of age or comprehensive consent evidence.
- Deploy private network/VPN and HTTPS; reverse proxy max body size 11 MiB, restricted origins, backups and encrypted storage as institution requires. Do not expose development server to Internet. Actual community users must authorize microphone access.
- Harden audio decode in sandboxed worker; request throttling, quotas, identity verification/account recovery, backup restore, RLS/production security review and penetration test. SQLite is a pilot, not a scale promise.
- Withdrawal hides records from others and prevents audio access, but keeps the private record/file for institutional follow-up; implement approved deletion and retention process before live use.
- Add audio annotation/translation suggestions as separate structured revisions and offline queue, then integrate ASR with pinned registry if approved. Human verify all model output.
- Add independently controlled publication/export workflow (training consent, steward, source rights, review and privacy gate) later. No automatic public publishing.
