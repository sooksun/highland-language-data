"""Reproducibly fetch pinned external assets into ignored asset-cache/; plan by default."""
import argparse, hashlib, json, re
from pathlib import Path, PurePosixPath
ROOT=Path(__file__).resolve().parents[1]
def registry():
 return {a['id']:a for a in json.loads((ROOT/'assets/registry.json').read_text())}
def sha256(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def valid_path(s):
 p=PurePosixPath(s)
 return bool(s) and not p.is_absolute() and '..' not in p.parts and '\\' not in s
def validate(a):
 assert re.fullmatch(r'[0-9a-f]{40}',a['revision'])
 assert a['repo_type'] in ('model','dataset')
 assert a['total_bytes']==sum(f['bytes'] for f in a['files'])
 assert len({f['path'] for f in a['files']})==len(a['files'])
 for f in a['files']:
  assert valid_path(f['path']) and f['bytes']>=0
  if f.get('lfs_sha256'):assert re.fullmatch(r'[0-9a-f]{64}',f['lfs_sha256'])
def check_policy(a,research,review):
 if a['policy']=='reference_only':raise ValueError('Reference-only checkpoint: review loader and safety manually')
 if a['policy']=='research_only' and not research:raise ValueError('Noncommercial model: --allow-research-only required')
 if a['policy']=='private_review_only' and not review:raise ValueError('Raw text review required: --allow-private-review required')
def main():
 p=argparse.ArgumentParser();p.add_argument('ids',nargs='*');p.add_argument('--execute',action='store_true');p.add_argument('--allow-research-only',action='store_true');p.add_argument('--allow-private-review',action='store_true');p.add_argument('--max-gib',type=float,default=2)
 args=p.parse_args()
 all_assets=registry()
 if any(i not in all_assets for i in args.ids):p.error('Unknown asset ID')
 selected=[all_assets[i] for i in (args.ids or list(all_assets))]
 for a in selected:
  validate(a)
  print(f"{a['id']:26} {a['total_bytes']/1024**3:7.3f} GiB  {a['policy']:20} {a['repo']}@{a['revision'][:12]}")
 if not args.execute:return
 if not args.ids:p.error('Pass explicit IDs to download')
 try:
  for a in selected:check_policy(a,args.allow_research_only,args.allow_private_review)
 except ValueError as e:p.error(str(e))
 if sum(a['total_bytes'] for a in selected)>args.max_gib*1024**3:p.error('Download exceeds --max-gib')
 from huggingface_hub import hf_hub_download
 for a in selected:
  target=ROOT/'asset-cache'/a['id']
  for f in a['files']:
   path=Path(hf_hub_download(repo_id=a['repo'],repo_type=a['repo_type'],revision=a['revision'],filename=f['path'],local_dir=target))
   if path.stat().st_size!=f['bytes'] or (f.get('lfs_sha256') and sha256(path)!=f['lfs_sha256']):
    raise RuntimeError(f'Integrity mismatch: {path}')
  print(f'Verified {a["id"]}: {target}')
if __name__=='__main__':main()
