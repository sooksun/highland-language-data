import unittest
import csv
from scripts.validate_catalog import validate, ROOT, load, indexed
class CatalogTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(validate(), {'languages':9,'sources':26,'models':11,'benchmarks':3})
    def test_public_templates_empty(self):
        for path in (ROOT/'data/templates').glob('*.csv'):
            with path.open() as f:
                rows=list(csv.reader(f))
            self.assertEqual(len(rows),1,path.name)
    def test_source_rights_pending(self):
        for source in load('sources'):
            if source['access']=='bundled_reference':
                self.assertEqual(source['license'],'CC-BY-4.0')
                self.assertEqual(source['redistribution_rights'],'allowed')
            else:
                self.assertEqual(source['training_rights'],'unverified')
                self.assertEqual(source['redistribution_rights'],'unverified')
    def test_duplicate_detection(self):
        with self.assertRaises(ValueError): indexed([{'id':'x'},{'id':'x'}])
if __name__=='__main__': unittest.main()
