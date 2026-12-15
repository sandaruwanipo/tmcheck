import unittest,io,zipfile
from word_import import extract_word
class WordTests(unittest.TestCase):
 def test_synthetic(self):
  b=io.BytesIO(); lines=['Trademark summary','File: 123','Name: SUN','Filing date: 01/02/2025','Nice classes:','30 Tea','Owner(s):','Alpha (whose legal address is A)']
  with zipfile.ZipFile(b,'w') as z:z.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+''.join('<w:p><w:r><w:t>'+x+'</w:t></w:r></w:p>' for x in lines)+'</w:body></w:document>')
  r=extract_word(b.getvalue());self.assertEqual(r['number'],'123');self.assertEqual(r['mark'],'SUN');self.assertEqual(r['classes'],'30')
