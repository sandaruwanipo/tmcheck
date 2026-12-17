// NIPO printed card-view PDF parser. Keep columns separate and carry cards over page breaks.
const text=s=>String(s??'').replace(/[\uE000-\uF8FF]/g,'').trim();
const word=s=>text(s).replace(/\s+/g,' ');
export function applicationNumber(v){const s=String(v??'').trim();return (/^\d+$/.test(s)?s:s.match(/^LK\/T\/\d+\/(\d+)$/i)?.[1]||'').replace(/^0+(?=\d)/,'')}
export function parseNipoPages(pages){
 const cols=[[],[]], reports=[],anchors=pages.flatMap(p=>p.items.filter(x=>/^Nice Classes?:$/i.test(x.str?.trim())).map(x=>x.transform[4]/p.width));
 const two=anchors.some(x=>x<.5)&&anchors.some(x=>x>.5);
 for(let i=0;i<pages.length;i++){
  const p=pages[i];const all=p.items.filter(x=>x.transform&&x.str?.trim());
  const full=all.map(x=>x.str).join(' ');
  for(const m of full.matchAll(/Displaying\s+([\d,]+)\s*[-–]\s*([\d,]+)\s+of\s+([\d,]+)\s+results/gi))reports.push(m.slice(1).map(x=>Number(x.replaceAll(',',''))));
  for(let c=0;c<(two?2:1);c++){
   const items=all.filter(x=>(!two||(x.transform[4]>=p.width/2?1:0)===c)&&x.transform[5]>22&&x.transform[5]<p.height-22).sort((a,b)=>b.transform[5]-a.transform[5]||a.transform[4]-b.transform[4]);
   const lines=[];
   for(const item of items){const y=item.transform[5],last=lines.at(-1);if(last&&Math.abs(last.y-y)<2.1)last.items.push(item);else lines.push({y,items:[item]})}
   for(const l of lines){const raw=l.items.sort((a,b)=>a.transform[4]-b.transform[4]).map(x=>x.str).join(' ');const s=word(raw);if(s&&!/^https?:\/\/|^\d+\/\d+\/\d+,|^IP Database$/i.test(s))cols[c].push({s,page:i+1,icon:/[\uE000-\uF8FF]/.test(raw)})}
  }
 }
 const records=[];let incomplete=0,seenAnchors=0;
 for(const lines of cols){
  const inds=lines.map((l,i)=>/^Nice Classes?:/i.test(l.s)?i:-1).filter(i=>i>=0);
  for(let j=0;j<inds.length;j++){
   const i=inds[j];seenAnchors++;const title=lines[i-1]?.s||'',next=inds[j+1]??lines.length;
   const section=lines.slice(i,next===lines.length?next:next-1),get=key=>section.find(l=>l.s.toLowerCase().startsWith(key.toLowerCase()+':'))?.s.slice(key.length+1).trim()||'';
   const cls=get('Nice Classes')||get('Nice Class'),numLine=section.find(l=>/^Original Filing\b/i.test(l.s)),rawNo=numLine?.s.match(/LK\/T\/\d+\/\d+|\b\d{4,}\b/i)?.[0]||'';
   const number=applicationNumber(rawNo),classes=(cls.match(/\d+/g)||[]).map(Number).filter(n=>n>=1&&n<=45);
   if(!title||!number||!classes.length||/^(Status|Applicant|Representative|Registration|Number|Filing Date):/i.test(title)){incomplete++;continue}
   records.push({mark:title,number,originalNumber:rawNo,classes:[...new Set(classes)].join(', '),status:get('Status'),owner:get('Applicant'),date:get('Filing Date'),page:lines[i].page,sourceType:'NIPO PDF'});
  }
 }
 const report=reports[0]||null;
 const allText=pages.flatMap(p=>p.items.map(x=>x.str||'')).join(' ');
 const term=allText.match(/Mark\s*:\s*contains the word\s*['‘’]([^'‘’]+)['‘’]/i)?.[1]||'';
 return {records,report,term,incomplete,seenAnchors};
}
export function filterRecords(records,classes,number){
 return records.filter(r=>String(r.classes).match(/\d+/g)?.some(n=>classes.includes(+n))&&(!number||(/^\d+$/.test(r.number)&&BigInt(r.number)<BigInt(number))));
}
