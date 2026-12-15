import unittest,csv,json
from scripts.fetch_assets import registry,validate,check_policy,ROOT
from scripts.build_asjp import parse
from scripts.validate_catalog import load
class AssetTests(unittest.TestCase):
 def test_registry(self):
  models={m['id'] for m in load('models')}
  all_assets=registry()
  self.assertEqual(len(all_assets),13)
  self.assertEqual({k for k,a in all_assets.items() if a['repo_type']=='model'},models)
  for a in all_assets.values():validate(a)
 def test_policy(self):
  a=registry()
  for k in ['mms-tts-ahk','fineweb2-pilot','omni-llm-7b']:
   with self.assertRaises(ValueError):check_policy(a[k],False,False)
  check_policy(a['mms-tts-ahk'],True,False)
  check_policy(a['fineweb2-pilot'],False,True)
 def test_reference_integrity(self):
  rows,meta=parse()
  self.assertEqual(len(meta),7)
  self.assertEqual(len(rows),len({r['id'] for r in rows}))
  p=ROOT/'data/reference/asjp'
  with (p/'wordlists.csv').open() as f: saved=list(csv.DictReader(f))
  self.assertEqual(len(rows),len(saved))
  self.assertEqual([{k:str(v) for k,v in row.items()} for row in rows],saved)
  self.assertEqual(meta,json.loads((p/'manifest.json').read_text()))
  self.assertTrue(all(r['thai_gloss']=='' and r['review_status']=='external_reference' for r in saved))
if __name__=='__main__':unittest.main()
