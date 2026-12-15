# Run the private MVP
Prerequisites Python 3.12, FFmpeg and ffprobe. Start on isolated test machine, synthetic data first. Do not use real voices until community governance gate in mvp-research.md.
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-mvp.txt
export HIGHLAND_PILOT_DIR="$PWD/pilot-data"
export HIGHLAND_COOKIE_SECURE=0   # localhost HTTP testing only
.venv/bin/python -m app.manage pilot-speaker --name "ผู้ร่วมทดลอง" --role contributor --language ahk
.venv/bin/python -m app.manage pilot-reviewer1 --name "ผู้ตรวจ 1" --role reviewer --language ahk
.venv/bin/python -m app.manage pilot-reviewer2 --name "ผู้ตรวจ 2" --role reviewer --language ahk
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8080
```
Open http://127.0.0.1:8080. For private LAN users configure TLS via the school's existing proxy, set HIGHLAND_COOKIE_SECURE=1 and restrict network access. Do not expose to public internet. Set a dedicated protected data mount outside the checkout for a real pilot. Passwords are set interactively and not stored in source.

For verification:
```bash
.venv/bin/pip install httpx
.venv/bin/python -m unittest discover -s tests
```
Tests cover catalog/assets, scoped access, consent requirement, CSRF, review duplication, versioning and withdrawal, audio format and authorization. Separate actual iOS/Android, HTTPS, multi-user classroom network, accessibility and backup tests are required before field rollout.

Development verification: backend unittest and JS syntax checks run locally. Attempted mobile-width browser smoke test could not launch Chromium because executable was unavailable; no real-device UI validation claimed.
