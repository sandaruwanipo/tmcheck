import unittest,tempfile
from pathlib import Path
import server
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();server.DB=Path(self.tmp.name)/'test.db'
 def tearDown(self):self.tmp.cleanup()
 def test_empty(self):self.assertEqual(server.load()['cases'],[])
 def test_roundtrip(self):
  s={'version':1,'cases':[{'id':'x','evidence':[],'grounds':[],'mark':'TEST'}],'judgments':[]};server.save(s);self.assertEqual(server.load(),s)
 def test_invalid(self):
  with self.assertRaises(ValueError):server.save({'version':2})
 def test_invalid_evidence(self):
  with self.assertRaises(ValueError):server.save({'version':1,'cases':[{'id':'x','grounds':[],'evidence':[{'id':'a','source':'Other'}]}],'judgments':[]})
if __name__=='__main__':unittest.main()
