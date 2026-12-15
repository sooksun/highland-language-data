# Data model
Catalog JSON is suitable for the public read-only website. The database is for private editing and approval.
IDs are stable; language codes distinguish ISO 639-3 from project-specific tags. Every corpus record links a source. Audio object keys and consent references are private, never public URLs.
Lifecycle: draft -> reviewed -> approved or rejected; approved is not equivalent to publishable. Publication separately requires rights, community approval and privacy review. Track textual orthography, dialect, language, domain, version and split.
Exports: public corpus release should use a separate, manually reviewed and versioned export with no speaker identifiers or internal storage keys. Train/dev/test splits are speaker-grouped for speech. Never expose test set training data.
