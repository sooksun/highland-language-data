# Research and development
Start with Akha and Lahu; target 30 adult speakers, 30 audio hours, 3,000 glossary entries, 5,000 parallel sentences and 500 held-out translations per language. Targets are planning assumptions, not minimum requirements or completed work.

Days 1–30: local ASR baseline, orthography agreement, consent and intake app. Days 31–90: dataset and small-model adaptation, evaluator workflow. Months 4–12: translation, TTS feasibility, educational pilot and community-reviewed release.

Evaluate CER (character error rate) and WER where segmentation is appropriate; report by dialect, speaker and domain. Split speech by speaker, not random clips. Track code switching, latency/RTF, VRAM, translation adequacy by bilingual reviewers. Initial targets: CER <=15%, relative reduction >=20%, translation adequacy >=85%; revise after baseline. No local results exist yet.

Use Omnilingual ASR CTC 300M/1B/3B v2 for initial inference; benchmark MMS as research-only. Do not assume 7B benchmark performance translates to smaller checkpoints or real classroom speech. Optional TTS and translation require independent evaluation and licensing. RAG supplies verified reference context; it does not itself confer translation fluency.

Primary sources: data/catalog/sources.json. Reference evaluation: data/catalog/benchmarks.json. UNESCO and CARE provide policy context.
