"""Build the reference CSV from licensed ASJP texts; not a reviewed local dictionary."""
import csv, re, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/'data/reference/asjp'
LANGS={'AKHA':('ahk','ahk'),'LAHU':('lhu','lhu'),'LAHU_2':('lhu','lhu'),'LISU':('lis','lis'),'HMONG_DAW':('mww','mww'),'YAO':('ium','ium'),'MIAN_YUNNAN_BAIYANBIAN':('ium','ium')}
def parse():
 rows=[]; metadata=[]
 for tag,(lang,iso) in sorted(LANGS.items()):
  p=DIR/'raw'/f'{tag}.txt'
  b=p.read_bytes(); lines=b.decode('utf-8').splitlines()
  if not lines[0].startswith(tag+'{') or lines[1].split()[-1]!=iso: raise ValueError('Source identity mismatch: '+tag)
  n=0
  for line in lines[2:]:
   if not line.strip():continue
   m=re.fullmatch(r'(\d+) (.+?)\t(.+?)\s*//\s*',line)
   if not m:raise ValueError('Unrecognized ASJP format: '+line)
   number,gloss,form=m.groups()
   rows.append(dict(id=f'asjp-{tag.lower()}-{number}',language_id=lang,wordlist_id=tag,concept_number=int(number),english_gloss=gloss,asjp_form=form,thai_gloss='',notation='ASJP',source_id=f'asjp-{tag.lower()}',source_url=f'https://asjp.clld.org/languages/{tag}',license='CC-BY-4.0',review_status='external_reference'))
   n+=1
  metadata.append(dict(wordlist=tag,language_id=lang,rows=n,sha256=hashlib.sha256(b).hexdigest(),download_url=f'https://asjp.clld.org/languages/{tag}.txt'))
 return rows,metadata
def build():
 rows,metadata=parse()
 with (DIR/'wordlists.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 (DIR/'manifest.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n')
 print(f'{len(rows)} reference rows from {len(metadata)} lists')
if __name__=='__main__':build()
