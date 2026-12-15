-- PostgreSQL foundation. Private tables, no public grants; add and test app-specific access policies separately.
begin;
create schema if not exists highland;
revoke all on schema highland from public;
create table highland.languages (
 id text primary key, name_th text not null, name_en text not null,
 iso639_3 text check (iso639_3 is null or iso639_3 ~ '^[a-z]{3}$'),
 script text, asr_code text, phase text not null check (phase in ('pilot','expansion','research'))
);
create table highland.sources (
 id text primary key, title text not null, url text,
 training_rights text not null default 'unverified' check(training_rights in ('unverified','allowed','denied')),
 redistribution_rights text not null default 'unverified' check(redistribution_rights in ('unverified','allowed','denied')),
 license text, evidence_ref text
);
create table highland.consent_records (
 id uuid primary key default gen_random_uuid(), private_evidence_ref text not null,
 allow_training boolean not null default false, allow_publication boolean not null default false,
 allow_commercial boolean not null default false, withdrawn_at timestamptz
);
create table highland.speakers (
 id uuid primary key default gen_random_uuid(), pseudonym text unique not null,
 language_id text not null references highland.languages, consent_id uuid not null references highland.consent_records,
 split text not null check(split in ('train','dev','test')), unique(id,split)
);
create table highland.records (
 id uuid primary key default gen_random_uuid(), language_id text not null references highland.languages,
 source_id text not null references highland.sources,
 speaker_id uuid, kind text not null check(kind in ('lexicon','parallel_sentence','audio')),
 dialect text, script text, domain text, text_value text, thai_translation text,
 object_key text, duration_seconds numeric check(duration_seconds > 0),
 split text check(split in ('train','dev','test')), status text not null default 'draft' check(status in ('draft','reviewed','approved','rejected')),
 publication_approved boolean not null default false, community_approved boolean not null default false, privacy_reviewed boolean not null default false,
 created_at timestamptz not null default now(),
 foreign key(speaker_id,split) references highland.speakers(id,split),
 check(kind <> 'audio' or (speaker_id is not null and split is not null and object_key is not null and duration_seconds is not null)),
 check(kind = 'audio' or object_key is null),
 check(not publication_approved or (status='approved' and community_approved and privacy_reviewed))
);
create table highland.reviews (
 id uuid primary key default gen_random_uuid(), record_id uuid not null references highland.records,
 reviewer_ref text not null, decision text not null check(decision in ('approve','revise','reject')),
 note text, reviewed_at timestamptz not null default now()
);
create index records_language_status_idx on highland.records(language_id,status);
create index records_source_idx on highland.records(source_id);
alter table highland.languages enable row level security;
alter table highland.sources enable row level security;
alter table highland.consent_records enable row level security;
alter table highland.speakers enable row level security;
alter table highland.records enable row level security;
alter table highland.reviews enable row level security;
revoke all on all tables in schema highland from public;
-- No permissive RLS policies or publication view intentionally. Release export must check source rights and current consent.
commit;
