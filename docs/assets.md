# External asset collection v0.2

## Included in Git
Seven licensed ASJP wordlists, preserved raw and transformed to reference CSV. Attribution and per-list checksums in data/reference/asjp/. These are English gloss + ASJP phonetic notation, not community-verified Thai translations.

## Available through a pinned downloader
assets/registry.json records exact HF revision, license, files, byte sizes and SHA-256 where published. Pilot: OmniASR CTC 300M/1B/3B v2 (Transformers conversions). Original Meta 7B checkpoint is reference-only due to pickle-format loading concerns and large memory requirements. LLM 7B v2 is a candidate, not the same checkpoint as original benchmark. MMS adapters for ahk/lhu/lis and TTS models are noncommercial, explicit research opt-in only. Qwen is a general text-model candidate, not verified in these languages.

```bash
python3 scripts/fetch_assets.py
python3 -m venv .venv
.venv/bin/pip install huggingface_hub
.venv/bin/python scripts/fetch_assets.py omni-ctc-300m-v2 --execute
# Explicitly review source rights and text quality; downloads stay ignored:
.venv/bin/python scripts/fetch_assets.py fineweb2-pilot finepdfs-pilot --execute --allow-private-review
# Research-only TTS:
.venv/bin/python scripts/fetch_assets.py mms-tts-ahk mms-tts-lhu --execute --allow-research-only
```
Larger model downloads require an explicit --max-gib budget. No cloud inference, automatic execution of downloaded code, model training, or deployment. Do not publish raw corpora, weights or caches to Git.

## Dataset verification
FineWeb2 and FinePDFs: ODC-BY dataset license applies to database, not necessarily individual source documents; verify underlying rights, remove PII, deduplicate, review orthography and domains before training or redistributing. Seven target language Parquet files were downloaded to a temporary environment and byte count + published SHA-256 matched; not retained on GitHub or CNPP server. Exact file list is pinned in registry. Meta Omnilingual ASR Corpus is CC BY 4.0 but target config inspection found no matching ahk/lhu/lis config: language support does not imply publicly available training records. Google FLEURS is for Thai/Mandarin comparison. UNT archives stay link-only pending item-specific permission.

## Sources
- https://asjp.clld.org/download
- https://huggingface.co/datasets/HuggingFaceFW/fineweb-2
- https://huggingface.co/datasets/HuggingFaceFW/finepdfs
- https://huggingface.co/datasets/facebook/omnilingual-asr-corpus
- https://github.com/facebookresearch/omnilingual-asr
- https://huggingface.co/hf-audio/omniasr-ctc-300m-v2
