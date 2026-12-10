(function(){
if(typeof S==='undefined'||typeof gen==='undefined'||typeof ask==='undefined'||typeof cmd==='undefined'){console.log('chatfix: Seite passt nicht');return}
if(localStorage.getItem('b6Thr')===null)S.thr=2;
if(localStorage.getItem('b6Batch')===null)S.batch=256;
if(localStorage.getItem('b6Ctx')===null)S.ctx=2048;
S.tools=localStorage.getItem('b9Tools')==='1';
const SYSDE='Du bist Bumblebee, ein freundlicher Assistent auf einem iPhone. Antworte immer auf Deutsch, in kurzen, klaren, vollstaendigen Saetzen. Wenn du etwas nicht weisst, sag es ehrlich.';
const HINT='\n(Antworte auf Deutsch.)';
gen=async function(msgs,on){
 let text='';abort=new AbortController();
 const base={messages:msgs,max_tokens:S.tools?400:300,temperature:.3,top_p:.9,stream:true,abortSignal:abort.signal};
 let it;
 try{it=await W.createChatCompletion(Object.assign({top_k:40,repeat_penalty:1.1},base))}
 catch(e){if(abort.signal.aborted)return text;LOG('Sampler-Optionen abgelehnt: '+e.message);it=await W.createChatCompletion(base)}
 try{for await(const c of it){text=c.currentText!==undefined?c.currentText:text+((c.choices&&c.choices[0]&&c.choices[0].delta&&c.choices[0].delta.content)||'');on(text)}}catch(e){if(!abort.signal.aborted)throw e}
 return text};
ask=async function(text){
 if(S.busy)return;if(!S.ready){pr('e',S.load?'Modell laedt noch '+S.load+'% ...':'Noch kein Modell geladen. /laden');return}
 S.busy=true;$('#go').textContent='\u25a0';pr('u',text);hist.push({role:'user',content:text});let log='**Du:** '+text+'\n\n';
 try{for(let r=0;r<(S.tools?4:1);r++){
  const sys=S.tools?SYS+'\nGedaechtnis:\n'+(S.mem||'').slice(-800):SYSDE+((S.mem||'').trim()?'\nDas weisst du ueber den Nutzer:\n'+S.mem.slice(-500):'');
  const h=hist.slice(-6).map(x=>Object.assign({},x));
  if(!S.tools){for(let i=h.length-1;i>=0;i--)if(h[i].role==='user'){h[i].content+=HINT;break}}
  const msgs=[{role:'system',content:sys},...h];const e=pr('a','');const t0=performance.now();let n=0;
  const full=await gen(msgs,t=>{e.textContent=t;n++;$('#out').scrollTop=1e9});
  const sec=(performance.now()-t0)/1000;LOG('Antwort '+n+' Chunks in '+sec.toFixed(1)+' s ('+(n/Math.max(sec,.1)).toFixed(1)+' pro s)');
  if(!S.tools||!calls(full).length){say(full);log+='**Bumblebee:** '+full+'\n\n';hist.push({role:'assistant',content:full.slice(0,1500)});pr('s','\u2248 '+(n/Math.max(sec,.1)).toFixed(1)+' Token/s \u00b7 '+sec.toFixed(1)+' s');break}
  const cs=calls(full);
  e.textContent=full.replace(/<tool_call>[\s\S]*$/,'').trim()||'(Werkzeug)';hist.push({role:'assistant',content:full.slice(0,1500)});
  for(const c of cs){pr('t','\u2699 '+c.name+' '+JSON.stringify(c.args).slice(0,160));const res=await runTool(c.name,c.args);pr('s',res.slice(0,240)+(res.length>240?' \u2026':''));hist.push({role:'user',content:'<tool_response>\n'+res.slice(0,2000)+'\n</tool_response>'});log+='_Werkzeug '+c.name+'_\n\n'}
 }}catch(e){pr('e','Fehler: '+e.message);LOG('Chatfehler: '+(e&&e.stack||e))}
 try{await fs.append('sessions/'+day()+'.md',log)}catch(e){}S.busy=false;$('#go').textContent='\u23ce'};
const _cmd=cmd;
cmd=async function(line){
 const m=line.trim().match(/^\/werkzeuge(?:\s+(an|aus))?$/i);
 if(m){if(m[1]){S.tools=m[1].toLowerCase()==='an';localStorage.b9Tools=S.tools?'1':'0'}return pr('s','Werkzeuge '+(S.tools?'AN (Dateien und Gedaechtnis, langsamer)':'AUS (nur Gespraech, schneller)')+'. Umschalten: /werkzeuge an | aus')}
 return _cmd(line)};
pr('s','v9: Gespraech auf Deutsch. Werkzeuge '+(S.tools?'an':'aus')+' (/werkzeuge an|aus) \u00b7 Threads '+S.thr+' (/threads N, danach Seite neu laden)');
})();
