import unittest, os
from pathlib import Path
from pdf_import import extract,parse
class PDFTests(unittest.TestCase):
 def test_sample(self):
  p=Path(os.environ.get('TEIS_SAMPLE_PDF','316624.pdf'))
  if not p.exists():self.skipTest('Supply original sample via TEIS_SAMPLE_PDF')
  r=extract(p.read_bytes());self.assertEqual(r['number'],'316624');self.assertEqual(r['mark'],'OTO BY SINGER FINANCE (logo)');self.assertEqual(r['date'],'2026-03-20');self.assertEqual(r['classes'],'35');self.assertEqual(r['owner'],'SINGER FINANCE (LANKA) PLC');self.assertEqual(r['priority'],'');self.assertEqual(r['logoSize'],[350,224]);self.assertTrue(r['logo'].startswith('data:image/png;base64,'));self.assertIn('Advertising',r['goods']);self.assertIn('COLOMBO',r['address']);self.assertEqual(r['status'],'(TM) Substantive Examination Done')
 def test_multiple(self):
  r=parse('File: 123\nTrademark\nName: TEST\nFiling date: 01/02/2025\nPriority applied: 01/01/2025\nNice classes:\n 9 Computers\n 35 Advertising\nOwner(s):\nAlpha (whose legal address is A)\nBeta (whose legal address is B)\nRepresentative:');self.assertEqual(r['classes'],'9, 35');self.assertEqual(r['owner'],'Alpha; Beta');self.assertEqual(r['priority'],'2025-01-01');self.assertEqual(r['priorityStatus'],'Not verified')
 def test_missing(self):self.assertEqual(parse('Name: TEST')['date'],'')
 def test_invalid(self):
  with self.assertRaises(ValueError):extract(b'not pdf')
