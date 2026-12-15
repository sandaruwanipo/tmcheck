import re, base64
from datetime import datetime
import fitz
LABELS=['File','Status','Filing date','Publication date','Name','Type','Disclaimer','Priority applied','Nice classes','Owner(s)','Representative','Address for Service','Registration','Registration No.','Registration date','Entitlement date','Expiration date','Priority accepted']
def parse(text):
 pattern=r'^\s*('+ '|'.join(re.escape(x) for x in LABELS)+r')\s*:?\s*(?=\S|$)'
 # Match labels only at line starts; do not consume subsequent lines.
 pattern=r'^[ \t]*('+ '|'.join(re.escape(x) for x in sorted(LABELS,key=len,reverse=True))+r')[ \t]*(?::[ \t]*|(?=\n|$))'
 matches=list(re.finditer(pattern,text,re.M)); fields={m.group(1):text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)].strip() for i,m in enumerate(matches)}
 clean=lambda s:' '.join(s.split())
 warnings=[]
 def date(s):
  m=re.search(r'\b\d{2}/\d{2}/\d{4}\b',s)
  if m:
   try:return datetime.strptime(m.group(),'%d/%m/%Y').date().isoformat()
   except ValueError:pass
  return ''
 number=fields.get('File','').splitlines()[0].strip() if fields.get('File') else ''
 if not re.fullmatch(r'\d+',number):number='';warnings.append('Application number missing or unrecognized')
 classes=[]
 for m in re.finditer(r'^\s*(\d{1,2})\s+([^\n]*(?:\n(?!\s*\d{1,2}\s+)[^\n]*)*)',fields.get('Nice classes',''),re.M):
  if 1<=int(m[1])<=45:classes.append({'class':m[1],'goods':clean(m[2])})
 owners=[]; raw=fields.get('Owner(s)','')
 for m in re.finditer(r'([^\n]+?)\s*\(whose legal address is\s+(.*?)\)',raw,re.S|re.I):owners.append({'name':clean(m[1]),'address':clean(m[2])})
 if raw and not owners:warnings.append('Owner formatting unrecognized; review raw owner block')
 priority=fields.get('Priority applied',''); accepted=fields.get('Priority accepted','')
 dates=re.findall(r'\b\d{2}/\d{2}/\d{4}\b',priority)
 pd=date(priority) if len(set(dates))==1 else ''
 if priority:warnings.append('Verify priority claim and entitlement against original record')
 if not classes:warnings.append('No recognized Nice class rows')
 result=dict(number=number,mark=clean(fields.get('Name','')),date=date(fields.get('Filing date','')),priority=pd,priorityStatus='Not verified',owner='; '.join(o['name'] for o in owners) or clean(raw),classes=', '.join(dict.fromkeys(x['class'] for x in classes)),goods='\n'.join((x['class']+': ' if len(classes)>1 else '')+x['goods'] for x in classes),owners=owners,ownerRaw=raw,address='; '.join(o['address'] for o in owners),status=clean(fields.get('Status','')),markType=clean(fields.get('Type','')),priorityRaw=priority,priorityAcceptedRaw=accepted,classDetails=classes,warnings=warnings)
 for k in ('mark','date'):
  if not result[k]:warnings.append('Missing '+k+'; manual review required')
 return result

def extract(data):
 if not data.startswith(b'%PDF-'):raise ValueError('Not a PDF')
 with fitz.open(stream=data,filetype='pdf') as doc:
  if doc.needs_pass:raise ValueError('Password-protected PDF not supported')
  if len(doc)>30:raise ValueError('Maximum 30 pages per summary')
  text='\n'.join(p.get_text(sort=True) for p in doc)
  if not text.strip():raise ValueError('No selectable text; scanned PDF requires manual entry')
  if 'Trademark summary' not in text:raise ValueError('Not a recognized IPAS trademark summary')
  r=parse(text); images={i[0]:i for p in doc for i in p.get_images(full=True)}
  if len(images)==1:
   x=next(iter(images)); pix=fitz.Pixmap(doc,x)
   if pix.width*pix.height>10_000_000:r['warnings'].append('Embedded image too large')
   else:
    if pix.n>4 or pix.colorspace and pix.colorspace.n>3:pix=fitz.Pixmap(fitz.csRGB,pix)
    b=pix.tobytes('png')
    if len(b)<=2_000_000:r['logo']='data:image/png;base64,'+base64.b64encode(b).decode();r['logoSize']=[pix.width,pix.height]
    else:r['warnings'].append('Embedded image exceeds storage limit')
  elif images:r['warnings'].append('Multiple embedded images; logo not selected automatically')
  else:r['warnings'].append('No embedded logo found')
  return r
