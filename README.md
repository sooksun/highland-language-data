# Highland Language Data

คลังข้อมูลและโครงสร้างพื้นฐานสำหรับ AI ภาษาชาติพันธุ์บนพื้นที่สูง โดยเริ่มจากภาษาอาข่า (ahk) และลาหู่ (lhu) และวางแนวทางขยายสู่ภาษาจีนยูนนานและภาษาอื่น ๆ

**สถานะ:** Foundation v0.2 — 15 ธันวาคม 2569. มีชุดคำศัพท์อ้างอิง ASJP พร้อมทะเบียนและตัวดาวน์โหลดโมเดล/คลังข้อความที่ระบุเวอร์ชัน ยังไม่มีข้อมูลเสียงหรือคำแปลท้องถิ่นที่ชุมชนรับรอง และยังไม่ได้ benchmark โมเดลในพื้นที่

## โครงสร้าง
- `data/catalog/` — ทะเบียนภาษา แหล่งข้อมูล โมเดล และผลที่ผู้พัฒนาเผยแพร่
- `data/reference/asjp/` — คลังคำศัพท์อ้างอิง CC BY 4.0 (ASJP transcription, English gloss)
- `assets/registry.json` — pinned model/corpus files with checksums; download into ignored asset-cache/ using scripts/fetch_assets.py
- `data/templates/` — CSV สำหรับนำเข้าข้อมูลที่ได้รับอนุญาต (เฉพาะหัวตาราง)
- `schemas/` — JSON Schema สำหรับข้อมูลระเบียนที่เผยแพร่ได้
- `db/migrations/` — PostgreSQL/Supabase schema สำหรับ backend ของเว็บแอป
- `docs/` — แนวทางวิจัย สถาปัตยกรรม API และธรรมาภิบาลข้อมูล
- `scripts/`, `tests/` — ตรวจสอบความถูกต้องเบื้องต้น

## Quick start
```sh
python3 scripts/validate_catalog.py
python3 -m unittest discover -s tests
```

อ่าน [แผนวิจัย](docs/research.md), [Data governance](docs/governance.md), [แผนเว็บแอป](docs/web-app.md) และ [Data model](docs/data-model.md) ก่อนสร้างระบบจริง

Public repository นี้ไม่ใช่ที่จัดเก็บไฟล์เสียงดิบ ข้อมูลระบุตัวบุคคล หนังสือยินยอม หรือข้อมูลพิธีกรรมที่จำกัดสิทธิ์. แหล่งภายนอกที่ยังไม่ทราบสิทธิ์เก็บเป็นลิงก์เท่านั้น; ASJP เป็นข้อยกเว้นสำหรับข้อมูลอ้างอิง CC BY 4.0 ไม่ใช่ข้อมูลรับรองโดยชุมชน. ไม่ควรตีความการเผยแพร่ repo เป็นการอนุญาตให้ใช้ชุดข้อมูลหรือโมเดลจากบุคคลภายนอก.

ดู [Asset collection](docs/assets.md) สำหรับวิธีดาวน์โหลดโมเดลและข้อมูลที่กำหนดเวอร์ชันแล้ว

## Private MVP (v0.3 development)
A runnable pilot for adult contributors, audio and vocabulary intake, human translation and independent review. See [research and gates](docs/mvp-research.md) and [test installation](docs/run-mvp.md). Do not deploy with real community data until the governance and security gates are approved; no public dataset export or AI translation yet.
