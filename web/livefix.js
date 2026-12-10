(function(){
if(typeof S==='undefined'||typeof pr==='undefined'||typeof fs==='undefined')return;
const isLive=location.pathname==='/live'||/[?&]live=1/.test(location.search);
let part=1,sessBytes=0,msgCount=0;
const MAX_BYTES=150000,MAX_MSGS=60;
const stamp=()=>new Date().toISOString().replace(/[-:T]/g,'').slice(0,14);
const baseName=isLive?('sessions/live-'+stamp()):('sessions/'+day());
const sessPath=()=>part===1?baseName+'.md':baseName+'-part'+part+'.md';

if(isLive){
  hist=[];
  pr('o','LIVE-CHAT aktiv: neuer Speicher, eigene Datei '+sessPath());
}

const keys=$('#keys');
if(keys){
  const bLive=document.createElement('button');
  bLive.textContent='LIVE-CHAT';
  bLive.onclick=()=>{
    const u='/live?v='+Date.now();
    const w=window.open(u,'_blank');
    if(!w||w.closed)location.href=u;
  };
  keys.appendChild(bLive);

  const bFile=document.createElement('button');
  bFile.textContent='DATEI+';
  bFile.onclick=async()=>{
    const p=prompt('Dateipfad in HomeLab (z.B. notiz.md):','notiz.md');
    if(!p)return;
    const c=prompt('Inhalt fuer '+p+':','');
    if(c===null)return;
    const r=await fs.write(p,c);
    if(r&&r.ok){
      pr('o','Gespeichert: '+p);
      addDl(p,c);
    }else pr('e','Fehler beim Speichern');
  };
  keys.appendChild(bFile);
}

function addDl(name,content){
  const a=document.createElement('a');
  a.textContent='[Download '+name+']';
  a.download=name.split('/').pop();
  a.href=URL.createObjectURL(new Blob([content],{type:'text/plain;charset=utf-8'}));
  a.style.cssText='color:#5fd7ff;display:inline-block;margin:2px 0 6px;font-size:12px';
  $('#out').appendChild(a);
  $('#out').appendChild(document.createElement('br'));
  $('#out').scrollTop=1e9;
}

const _append=fs.append.bind(fs);
fs.append=async function(p,c){
  if(p.startsWith('sessions/')){
    p=sessPath();
    sessBytes+=c.length;
    msgCount++;
    const r=await _append(p,c);
    if(sessBytes>=MAX_BYTES||msgCount>=MAX_MSGS){
      const done=p;
      part++;sessBytes=0;msgCount=0;
      hist=hist.slice(-2);
      pr('o','Datei voll -> lokal gesichert: '+done+'. Neue Datei: '+sessPath());
    }
    return r;
  }
  return _append(p,c);
};

const _cmd=cmd;
cmd=async function(line){
  const m=line.trim().match(/^\/datei\s+(\S+)\s+([\s\S]+)$/i);
  if(m){
    const r=await fs.write(m[1],m[2]);
    if(r&&r.ok){pr('o','Gespeichert: '+m[1]);addDl(m[1],m[2]);return;}
    return pr('e','Fehler beim Speichern');
  }
  return _cmd(line);
};
})();
