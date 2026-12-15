'use strict';
const Smart=(()=>{
const norm=s=>String(s||'').normalize('NFKC').toUpperCase().trim();
function predictions(mark){let m=norm(mark).replace(/\s*\(LOGO\)$/,'');let out=new Set([m]);let words=m.split(/\s+/).filter(w=>w.length>1&&!['BY','THE','AND','OF'].includes(w));for(let w of words){out.add(w);if(w==='SUN')for(let x of ['SON','ZUN','ZON','SUNN','SOON'])out.add(x);for(let [a,b] of [['S','Z'],['U','O'],['C','K'],['C','S'],['F','PH'],['V','W'],['I','Y'],['A','E'],['O','U'],['S','5'],['O','0']]){let i=w.indexOf(a);if(i>=0)out.add(w.slice(0,i)+b+w.slice(i+a.length));}}return [...out].filter(Boolean).slice(0,60)}
function number(s){let m=String(s||'').trim().match(/^(?:LK\/T\/1\/)?(\d+)$/i);return m?Number(m[1]):null}
function eligible(source,r,limit){if(source==='NIPO'){let a=number(r.ref),b=number(limit);return a===null||b===null?'review':a<b?'include':'exclude'}let s=norm(r.status);return ['REGISTERED','PENDING'].includes(s)?'include':!s||s==='ACTIVE'||s==='UNKNOWN'?'review':'exclude'}
function score(a,b){a=norm(a);b=norm(b);if(!a||!b)return 0;let d=Array.from({length:b.length+1},(_,i)=>i);for(let i=1;i<=a.length;i++){let prev=d[0];d[0]=i;for(let j=1;j<=b.length;j++){let old=d[j];d[j]=Math.min(d[j]+1,d[j-1]+1,prev+(a[i-1]!==b[j-1]));prev=old}}return Math.round(100*(1-d[b.length]/Math.max(a.length,b.length)))}
return {predictions,number,eligible,score};})();
if(typeof module!=='undefined')module.exports=Smart;
