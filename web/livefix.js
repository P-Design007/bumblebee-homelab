(function(){
if(typeof S==='undefined'||typeof pr==='undefined'||typeof fs==='undefined')return;
const isLive=location.pathname==='/live'||/[?&]live=1/.test(location.search);
let part=1,sessBytes=0,msgCount=0;
const MAX_BYTES=150000,MAX_MSGS=60,MAX_DOM=300,MAX_HIST=20;
const stamp=()=>new Date().toISOString().replace(/[-:T]/g,'').slice(0,14);
const baseName=isLive?('sessions/live-'+stamp()):('sessions/'+day());
const sessPath=()=>part===1?baseName+'.md':baseName+'-part'+part+'.md';
function prune(){
  const o=$('#out');
  while(o.childNodes.length>MAX_DOM)o.removeChild(o.firstChild);
  if(hist.length>MAX_HIST)hist.splice(0,hist.length-MAX_HIST);
}
if(isLive){
  hist=[];
  pr('o','LIVE-CHAT aktiv: neuer Speicher, eigene Datei '+sessPath());
}
const keys=$('#keys');
if(keys){
  const bLive=document.createElement('button');
  bLive.textContent=isLive?'ZUM CHAT':'LIVE-CHAT';
  bLive.onclick=()=>{location.href=(isLive?'/':'/live')+'?v='+Date.now()};
  keys.appendChild(bLive);
  const bFile=document.createElement('button');
  bFile.textContent='DATEI+';
  bFile.onclick=async()=>{
    const p=prompt('Dateipfad in HomeLab (z.B. notiz.md):','notiz.md');
    if(!p)return;
    const c=prompt('Inhalt fuer '+p+':','');
    if(c===null)return;
    await saveFile(p,c);
  };
  keys.appendChild(bFile);
}
function addDl(name,content){
  const a=document.createElement('a');
  a.textContent='[Download '+name+']';
  a.download=name.split('/').pop();
  a.href=URL.createObjectURL(new Blob([content],{type:'text/plain;charset=utf-8'}));
  a.style.cssText='display:block;color:#5fd7ff;font-size:12px;margin:2px 0 6px';
  $('#out').appendChild(a);
  $('#out').scrollTop=1e9;
}
async function saveFile(p,c){
  const r=await fs.write(p,c);
  if(r&&r.ok){pr('o','Gespeichert: '+p+(S.api?' (HomeLab)':' (nur lokal, Server aus)'));addDl(p,c)}
  else pr('e','Fehler beim Speichern: '+((r&&r.error)||'unbekannt'));
}
const _append=fs.append.bind(fs);
fs.append=async function(p,c){
  if(p.indexOf('sessions/')!==0)return _append(p,c);
  p=sessPath();sessBytes+=c.length;msgCount++;
  const r=await _append(p,c);
  prune();
  if(sessBytes>=MAX_BYTES||msgCount>=MAX_MSGS){
    const done=p;part++;sessBytes=0;msgCount=0;hist.splice(0,Math.max(0,hist.length-2));
    pr('o','Datei voll, gesichert: '+done+' -> neue Datei '+sessPath());
  }
  return r;
};
const _cmd=cmd;
cmd=async function(line){
  const m=line.trim().match(/^\/datei\s+(\S+)\s+([\s\S]+)$/i);
  if(m)return saveFile(m[1],m[2]);
  if(/^\/live$/i.test(line.trim())){location.href='/live?v='+Date.now();return}
  return _cmd(line);
};
})();
