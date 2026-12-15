import io, zipfile, base64
from xml.etree import ElementTree as ET
from pdf_import import parse
import fitz
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def extract_word(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  if sum(x.file_size for x in z.infolist())>60_000_000:raise ValueError('Expanded Word document too large')
  root=ET.fromstring(z.read('word/document.xml'))
  lines=[''.join(t.text or '' for t in p.iter(W+'t')) for p in root.iter(W+'p')]
  text='\n'.join(lines)
  if 'Trademark summary' not in text:raise ValueError('Unrecognized IPAS summary')
  r=parse(text)
  imgs=[x for x in z.namelist() if x.startswith('word/media/') and x.lower().endswith(('.png','.jpg','.jpeg'))]
  if len(imgs)==1:
   p=fitz.Pixmap(z.read(imgs[0]))
   if p.width*p.height<=10_000_000:
    b=p.tobytes('png')
    if len(b)<=2_000_000:r['logo']='data:image/png;base64,'+base64.b64encode(b).decode();r['logoSize']=[p.width,p.height]
  else:r['warnings'].append('Verify logo manually: no unique supported embedded image')
  return r
