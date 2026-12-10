(()=>{
const GW='http://127.0.0.1:31417';let LAST=[];
const allow=()=>{try{return JSON.parse(localStorage.b7Allow||'[]')}catch(e){return[]}};
async function gate(u){let h;try{h=new URL(u).hostname}catch(e){return false}if(allow().includes(h))return true;if(!confirm('Bumblebee will '+h+' abrufen (nur Lesen, isoliert). Erlauben?'))return false;localStorage.b7Allow=JSON.stringify(allow().concat(h));return true}
const gw=async p=>(await fetch(GW+p)).json();
const NOGW='Web-Gateway nicht erreichbar (Port 31417). In a-Shell: python3 bumblebee_start.py';
async function wfetch(u){if(!await gate(u))return{error:'Nutzer hat abgelehnt'};try{const r=await gw('/fetch?url='+encodeURIComponent(u));if(r.ok)LAST=r.links||[];return r}catch(e){return{error:NOGW}}}
async function wsearch(q){if(!await gate('https://duckduckgo.com'))return{error:'Nutzer hat abgelehnt'};try{const r=await gw('/search?q='+encodeURIComponent(q));if(r.ok)LAST=r.results.map(x=>({t:x.title,u:x.url}));return r}catch(e){return{error:NOGW}}}
const _rt=runTool;
runTool=async(n,a)=>{a=a||{};
 if(n==='web_search'){const r=await wsearch(String(a.query||''));if(r.error)return'FEHLER: '+r.error;return r.results.map((x,i)=>'['+(i+1)+'] '+x.title+' - '+x.url+(x.snippet?' - '+x.snippet.slice(0,100):'')).join('\n')||'keine Treffer'}
 if(n==='web_fetch'){const r=await wfetch(String(a.url||''));if(r.error)return'FEHLER: '+r.error;return(r.title||'')+'\n'+(r.text||'').slice(0,1400)}
 return _rt(n,a)};
const EXTRA='\nWeitere Werkzeuge, gleiches <tool_call>-Format: '+JSON.stringify([{name:'web_search',description:'Sucht im Web.',parameters:{type:'object',properties:{query:{type:'string'}},required:['query']}},{name:'web_fetch',description:'Liest eine Webseite als Text.',parameters:{type:'object',properties:{url:{type:'string'}},required:['url']}}]);
const _gen=gen;gen=(msgs,on)=>{msgs=msgs.slice();msgs[0]=Object.assign({},msgs[0],{content:msgs[0].content+EXTRA});return _gen(msgs,on)};
function showRes(r){if(r.error)return pr('e',r.error);pr('o',(r.title||r.final||'')+'  ('+Math.round((r.bytes||0)/1024)+' KB)');pr('a',(r.text||'').slice(0,3500));if(LAST.length)pr('s','Links: '+Math.min(LAST.length,80)+' · /links zeigt sie, /oeffne <nr> folgt einem Link')}
const _cmd=cmd;
cmd=async line=>{const [c,...r]=line.trim().split(/\s+/),a=r.join(' ');
 if(c==='/hilfe'){await _cmd(line);return pr('s','Web: /web <adresse|suchbegriff>  /links  /oeffne <nr>  /rechte  /rechte-loeschen  /browser (eigener Browser, Port 31417)')}
 if(c==='/web'){if(!a)return pr('e','/web <adresse|suchbegriff>');if(/^https?:\/\//i.test(a)||/^[\w-]+(\.[\w-]+)+(\/\S*)?$/.test(a)){return showRes(await wfetch(/^https?:/i.test(a)?a:'https://'+a))}
  const r=await wsearch(a);if(r.error)return pr('e',r.error);pr('o','Suche ('+r.engine+'): '+a);r.results.forEach((x,i)=>pr('s','['+(i+1)+'] '+x.title+'\n    '+x.url+(x.snippet?'\n    '+x.snippet.slice(0,120):'')));return pr('s','/oeffne <nr> liest die Seite.')}
 if(c==='/links'){return pr('s',LAST.length?LAST.slice(0,40).map((l,i)=>'['+(i+1)+'] '+l.t+'\n    '+l.u).join('\n'):'Keine Links. Erst /web benutzen.')}
 if(c==='/oeffne'){const l=LAST[+a-1];if(!l)return pr('e','Link '+a+' gibt es nicht. /links');return showRes(await wfetch(l.u))}
 if(c==='/rechte'){return pr('s',allow().length?'Erlaubte Seiten:\n'+allow().join('\n'):'Noch keine Seite erlaubt. Bumblebee fragt bei jeder neuen Domain.')}
 if(c==='/rechte-loeschen'){localStorage.removeItem('b7Allow');return pr('s','Alle Freigaben gelöscht.')}
 if(c==='/browser'){const u=GW+'/browser';pr('o','Browser: '+u);window.open(u,'_blank');return}
 return _cmd(line)};
LOG('web.js aktiv');
})();
