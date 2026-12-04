// Pamela's live voice on Gemini Live. Ride form tools run here in the page.
(function(){
 // Spanish page gets Spanish labels; Pamela is told to answer in Spanish too.
 const ES=document.documentElement.lang==='es',L=(en,es)=>ES?es:en;
 const css=document.createElement('style');css.textContent=`
 .pam{position:fixed;right:16px;bottom:16px;z-index:60;display:flex;align-items:center;gap:var(--space-sm);max-width:min(420px,calc(100vw - 32px));padding:var(--space-xs) var(--space-sm) var(--space-xs) var(--space-xs);border-radius:var(--radius-pill);background:var(--color-paper);color:var(--color-ink);box-shadow:0 8px 32px #01285740;font:500 15px/1.35 var(--font-body)}
 .pam img{width:44px;height:44px;border-radius:50%;flex:none}
 .pam-text{display:flex;flex-direction:column;min-width:0}
 .pam-status{font-size:13px;color:var(--color-muted)}
 .pam-say{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
 .pam button{flex:none;min-height:44px;padding:0 var(--space-md);border:0;border-radius:var(--radius-pill);background:var(--color-accent);color:var(--color-accent-ink);font:inherit;cursor:pointer}
 .pam.off:not(.live){opacity:0;transform:translateY(16px);pointer-events:none}
 .pam{transition:opacity .2s,transform .2s}
 .pam.live button{background:#b3261e;color:#fff}
 .pam-panel{position:fixed;right:16px;bottom:88px;z-index:61;display:flex;flex-direction:column;gap:var(--space-xs);width:min(420px,calc(100vw - 32px));max-height:min(60vh,460px);padding:var(--space-sm);border-radius:24px;color:#eef9f7;font:500 15px/1.4 var(--font-body)}
 .pam-panel[hidden]{display:none}
 .pam-log{flex:1;min-height:0;overflow-y:auto;display:flex;flex-direction:column;gap:6px}
 .pam-log p{margin:0;padding:8px 12px;border-radius:16px;max-width:88%;background:rgba(255,255,255,.1)}
 .pam-log p.me{align-self:flex-end;background:rgba(154,237,221,.25)}
 .pam-row{display:flex;gap:var(--space-xs);align-items:center}
 .pam-row input{flex:1;min-width:0;min-height:44px;padding:0 var(--space-sm);border:1px solid rgba(201,247,239,.45);border-radius:999px;background:rgba(255,255,255,.08);color:inherit;font:inherit}
 .pam-row input::placeholder{color:rgba(238,249,247,.6)}
 .pam-panel button{flex:none;min-height:44px;min-width:44px;padding:0 var(--space-sm);cursor:pointer;font:inherit}
 .pam-mic[aria-pressed="true"]{opacity:.6}
 .pam-hint{margin:0;font-size:13px;color:rgba(238,249,247,.75)}`;
 document.head.append(css);
 const bar=document.createElement('div');bar.className='pam';bar.setAttribute('role','region');bar.setAttribute('aria-label',L('Talk to Pamela','Hablar con Pamela'));
 bar.innerHTML=ES?'<img src="/assets/pamela-avatar.webp" alt=""><span class="pam-text"><span class="pam-status">Pamela, asistente de viajes</span><span class="pam-say" aria-live="polite">Pregunte por un viaje</span></span><button type="button">Hablar con Pamela</button>':'<img src="/assets/pamela-avatar.webp" alt=""><span class="pam-text"><span class="pam-status">Pamela, ride assistant</span><span class="pam-say" aria-live="polite">Ask about a ride</span></span><button type="button">Talk to Pamela</button>';
 document.body.append(bar);
 // Call panel: opens with the call so the visitor can keep talking, mute the mic, or type instead.
 const panel=document.createElement('div');panel.className='pam-panel';panel.hidden=true;panel.setAttribute('role','dialog');panel.setAttribute('aria-label',L('Conversation with Pamela','Conversación con Pamela'));
 panel.innerHTML=ES?'<div class="pam-log" aria-live="polite"></div><p class="pam-hint">Hable cuando quiera o escriba abajo.</p><form class="pam-row"><button type="button" class="pam-mic" aria-pressed="false" aria-label="Silenciar micrófono">🎤</button><input maxlength="1200" placeholder="Escriba un mensaje…" aria-label="Escriba un mensaje a Pamela" autocomplete="off"><button type="submit">Enviar</button></form>':'<div class="pam-log" aria-live="polite"></div><p class="pam-hint">Talk any time, or type below.</p><form class="pam-row"><button type="button" class="pam-mic" aria-pressed="false" aria-label="Mute microphone">🎤</button><input maxlength="1200" placeholder="Type a message…" aria-label="Type a message to Pamela" autocomplete="off"><button type="submit">Send</button></form>';
 document.body.append(panel);
 const log=panel.querySelector('.pam-log'),hint=panel.querySelector('.pam-hint'),form=panel.querySelector('form'),field=form.querySelector('input'),mic=panel.querySelector('.pam-mic');
 const addLine=(t,me)=>{const p=document.createElement('p');if(me)p.className='me';p.textContent=t;log.append(p);log.scrollTop=log.scrollHeight;};
 const status=bar.querySelector('.pam-status'),say=bar.querySelector('.pam-say'),btn=bar.querySelector('button');
 const setStatus=t=>{status.textContent=t;};
 // Ride form helpers (moved from the old player so it no longer loads on the page).
 const $=id=>document.getElementById(id);
 function prefill(d={}){
  const f=$('ride-form');if(!f)return JSON.stringify({success:false,message:'No form on this page; ask them to call 214-566-3869.'});
  const map={name:'passenger-name',phone:'contact-phone',pickup:'pickup',destination:'destination',arrival:'arrival',needs:'needs'},filled=[];
  for(const [k,id] of Object.entries(map)){const v=d[k],el=$(id);if(typeof v!=='string'||!v.trim()||!el)continue;if(k==='arrival'&&!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(v))continue;el.value=v.slice(0,k==='needs'?1000:250);filled.push(k);}
  if(typeof d.service==='string'){const el=$('service'),t=d.service.toLowerCase();const o=[...el.options].find(o=>o.value.toLowerCase()===t)||[...el.options].find(o=>t.includes(o.value.toLowerCase().split(' ')[0]));if(o){el.value=o.value;filled.push('service');}}
  if(typeof d.journey==='string'){const v=d.journey.toLowerCase();$('return').value=/recurr|repeat|weekly|dialysis/.test(v)?'Recurring schedule':/return|round/.test(v)?'Return ride needed':'One way';filled.push('journey');}
  return JSON.stringify({success:true,filled,message:'Draft filled on the page. Nothing is sent yet. Read the key details back; when the visitor says yes, call submit_ride_request with confirmed true.'});
 }
 async function submitRequest(d={}){
  const f=$('ride-form');if(!f)return JSON.stringify({sent:false,message:'No form on this page; ask them to call 214-566-3869.'});
  if(d.confirmed!==true)return JSON.stringify({sent:false,message:'Read the details back and get a clear yes before sending.'});
  if(['name','phone','service','pickup','destination','arrival','journey','needs'].some(k=>d[k]))prefill(d);
  if(!f.checkValidity())return JSON.stringify({sent:false,missing:[...f.elements].filter(e=>e.required&&!e.value).map(e=>e.name),message:'Ask for the missing details first.'});
  try{const r=await fetch('/api/ride-request/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...Object.fromEntries(new FormData(f)),lang:document.documentElement.lang==='es'?'es':'en'})});
   if(r.ok){f.reset();return JSON.stringify({sent:true,message:'Sent to the team. Tell the visitor the team will call them back to confirm; it is not booked yet.'});}}catch{}
  f.requestSubmit?.();return JSON.stringify({sent:false,message:'Sending failed. Ask them to tap Email this request on the form or call 214-566-3869.'});
 }
 // Background films pause during a call so nothing competes with Pamela's audio.
 const films=()=>[...document.querySelectorAll('video')];let paused=[];
 const quiet=()=>{paused=films().filter(v=>!v.paused);paused.forEach(v=>v.pause());};
 const resume=()=>{paused.forEach(v=>v.play().catch(()=>{}));paused=[];};

 // Gemini Live (native audio), same approach as the Private Nightclub concierge: one model hears
 // the caller and answers in its own voice. Mic goes up as 16 kHz PCM, her 24 kHz PCM plays back
 // gaplessly, and playback stops the moment the caller talks over her.
 const b64=u8=>{let s='';for(let i=0;i<u8.length;i+=0x8000)s+=String.fromCharCode.apply(null,u8.subarray(i,i+0x8000));return btoa(s);};
 const fromB64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u;};
 const TOOLS={
  prepare_ride_request:a=>JSON.parse(prefill(a)),
  submit_ride_request:async a=>JSON.parse(await submitRequest(a)),
  get_dfw_weather:()=>fetch('https://api.open-meteo.com/v1/forecast?latitude=32.78&longitude=-96.8&current=temperature_2m,apparent_temperature,weather_code,precipitation,wind_speed_10m&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code&temperature_unit=fahrenheit&wind_speed_unit=mph&precipitation_unit=inch&timezone=America/Chicago&forecast_days=2').then(r=>r.json()),
  get_dfw_sports:a=>fetch('/api/sports/?team='+encodeURIComponent(a.team||'all')).then(r=>r.json()),
  get_drive_time:a=>fetch('/api/drive-time/?from='+encodeURIComponent(a.from||'')+'&to='+encodeURIComponent(a.to||'')).then(r=>r.json())
 };
 async function liveCall(cb){
  const t=await fetch('/api/live-token/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({lang:ES?'es':'en'})}).then(r=>r.ok?r.json():Promise.reject(new Error('token '+r.status)));
  const stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true}});
  const {GoogleGenAI,Modality}=await import('https://cdn.jsdelivr.net/npm/@google/genai@3.6.1/+esm');
  let inCtx=null,outCtx=null,src=null,rec=null;
  let session=null,muted=false,level=0,next=0,playing=new Set(),closed=false,heard='',said='',mode='listening';
  const setMode=m=>{if(m!==mode){mode=m;cb.onModeChange({mode});}};
  const stopAudio=()=>{playing.forEach(s=>{try{s.stop()}catch{}});playing.clear();next=0;setMode('listening');};
  const play=u8=>{if(!outCtx)return;const pcm=new Int16Array(u8.buffer,u8.byteOffset,u8.byteLength>>1),buf=outCtx.createBuffer(1,pcm.length,24000),ch=buf.getChannelData(0);for(let i=0;i<pcm.length;i++)ch[i]=pcm[i]/32768;
   const s=outCtx.createBufferSource();s.buffer=buf;s.connect(outCtx.destination);next=Math.max(next,outCtx.currentTime+0.04);s.start(next);next+=buf.duration;playing.add(s);setMode('speaking');
   s.onended=()=>{playing.delete(s);if(!playing.size)setMode('listening');};};
  const flushHeard=()=>{if(heard.trim())cb.onMessage({message:heard.trim(),source:'user'});heard='';};
  const finish=()=>{if(closed)return;closed=true;stopAudio();try{rec&&(rec.port?rec.port.onmessage=null:rec.onaudioprocess=null);rec?.disconnect();src?.disconnect()}catch{}stream.getTracks().forEach(x=>x.stop());inCtx?.close().catch(()=>{});outCtx?.close().catch(()=>{});try{session?.close()}catch{}cb.onDisconnect();};
  async function onMsg(m){
   const sc=m.serverContent;
   if(sc){
    if(sc.interrupted)stopAudio();
    if(sc.inputTranscription?.text)heard+=sc.inputTranscription.text;
    if(sc.outputTranscription?.text){flushHeard();said+=sc.outputTranscription.text;}
    for(const p of sc.modelTurn?.parts||[])if(p.inlineData?.data){flushHeard();play(fromB64(p.inlineData.data));}
    if(sc.turnComplete||sc.interrupted){flushHeard();if(said.trim())cb.onMessage({message:said.trim(),source:'ai'});said='';}
   }
   if(m.toolCall?.functionCalls?.length){
    const functionResponses=await Promise.all(m.toolCall.functionCalls.map(async f=>{let response;try{response={result:await (TOOLS[f.name]||(()=>({error:'unknown tool'})))(f.args||{})};}catch(e){response={error:'That lookup failed right now.'};}return {id:f.id,name:f.name,response};}));
    session?.sendToolResponse({functionResponses});
   }
  }
  const ai=new GoogleGenAI({apiKey:t.token,httpOptions:{apiVersion:'v1alpha'}});
  session=await ai.live.connect({model:t.model,config:{responseModalities:[Modality.AUDIO]},callbacks:{onopen:()=>{},onmessage:m=>{onMsg(m)},onerror:e=>{console.error('Pamela live:',e);cb.onError();},onclose:finish}});
  // Mic capture, as Nightclub does it: worklet connected to the output (some phones skip unconnected nodes), with an old-style fallback.
  const send=pcm=>{let m=0;for(let i=0;i<pcm.length;i+=16)m=Math.max(m,Math.abs(pcm[i]));level=m/32768;if(!muted&&session&&!closed)session.sendRealtimeInput({audio:{data:b64(new Uint8Array(pcm.buffer,pcm.byteOffset,pcm.byteLength)),mimeType:'audio/pcm;rate=16000'}});};
  inCtx=new AudioContext({sampleRate:16000});await inCtx.resume();src=inCtx.createMediaStreamSource(stream);
  try{await inCtx.audioWorklet.addModule('/worklets/pcm-recorder.js');rec=new AudioWorkletNode(inCtx,'pcm-recorder');rec.port.onmessage=e=>send(e.data);src.connect(rec);rec.connect(inCtx.destination);}
  catch{rec=inCtx.createScriptProcessor(2048,1,1);rec.onaudioprocess=e=>{const f=e.inputBuffer.getChannelData(0),pcm=new Int16Array(f.length);for(let i=0;i<f.length;i++){const v=Math.max(-1,Math.min(1,f[i]));pcm[i]=v<0?v*32768:v*32767;}send(pcm);};src.connect(rec);rec.connect(inCtx.destination);}
  outCtx=new AudioContext({sampleRate:24000});await outCtx.resume();
  cb.onConnect();
  session.sendClientContent({turns:[{role:'user',parts:[{text:'(The caller just connected. Greet them.)'}]}],turnComplete:true});
  return {
   endSession:async()=>finish(),
   sendUserMessage:text=>{stopAudio();session.sendClientContent({turns:[{role:'user',parts:[{text}]}],turnComplete:true});},
   sendUserActivity:()=>{},
   setMicMuted:v=>{muted=v;if(v)session.sendRealtimeInput({audioStreamEnd:true});}, // tells her the caller stopped talking, so a mute mid-sentence doesn't leave her waiting
   getInputVolume:()=>level
  };
 }
 let convo=null,connecting=false;
 async function start(){
  if(convo){await convo.endSession();return;}
  if(connecting)return;
  connecting=true;setStatus(L('Connecting…','Conectando…'));tabs?.postMessage('call');
  try{
   quiet();
   convo=await liveCall({
    onConnect:()=>{setStatus(L('Listening','Escuchando'));bar.classList.add('live');btn.textContent=L('End','Terminar');log.textContent='';panel.hidden=false;watchMic();},
    onDisconnect:()=>{convo=null;resume();bar.classList.remove('live');setStatus(L('Conversation ended','Conversación terminada'));btn.textContent=L('Talk to Pamela','Hablar con Pamela');panel.hidden=true;clearInterval(micTimer);mic.setAttribute('aria-pressed','false');},
    onModeChange:({mode})=>setStatus(mode==='speaking'?L('Pamela is speaking','Pamela está hablando'):L('Listening','Escuchando')),
    onMessage:({message,source})=>{if(source==='ai')say.textContent=message;addLine(message,source!=='ai');},
    onError:()=>setStatus(L('Connection problem. Please call 214-566-3869.','Problema de conexión. Llame al 214-566-3869.'))
   });
  }catch(err){
   console.error('Pamela:',err);
   setStatus(err?.name==='NotAllowedError'?L('Microphone access is needed to talk to Pamela','Se necesita acceso al micrófono para hablar con Pamela'):L('Pamela isn’t available right now','Pamela no está disponible en este momento'));
   say.textContent=L('You can call us at 214-566-3869.','Puede llamarnos al 214-566-3869.');
  }finally{connecting=false;if(!convo)resume();}
 }
 btn.addEventListener('click',start);
 // Typed messages go to the same call; she answers out loud and in the panel.
 form.addEventListener('submit',e=>{e.preventDefault();const t=field.value.trim();if(!t||!convo)return;addLine(t,true);convo.sendUserMessage(t);field.value='';});
 field.addEventListener('input',()=>convo?.sendUserActivity());
 mic.addEventListener('click',()=>{if(!convo)return;const off=mic.getAttribute('aria-pressed')!=='true';convo.setMicMuted(off);mic.setAttribute('aria-pressed',String(off));mic.setAttribute('aria-label',off?L('Unmute microphone','Activar micrófono'):L('Mute microphone','Silenciar micrófono'));hint.textContent=off?L('Mic off. Type below.','Micrófono apagado. Escriba abajo.'):L('Talk any time, or type below.','Hable cuando quiera o escriba abajo.');});
 // If no sound reaches her from the mic, say so instead of leaving the caller talking to nobody.
 let micTimer=0;
 function watchMic(){let heard=false,ticks=0;clearInterval(micTimer);micTimer=setInterval(()=>{if(!convo){clearInterval(micTimer);return;}if(convo.getInputVolume()>0.01)heard=true;if(++ticks===16){clearInterval(micTimer);if(!heard&&mic.getAttribute('aria-pressed')!=='true')hint.textContent=L('Your microphone isn’t coming through. Type below instead.','No recibimos audio de su micrófono. Escriba abajo.');}},500);}
 document.addEventListener('click',e=>{if(e.target.closest('.talk-pamela,.reception-launcher')){e.preventDefault();e.stopImmediatePropagation();start();}},true);
 // One live call per browser: a call starting in another tab ends this one.
 const tabs='BroadcastChannel' in window?new BroadcastChannel('pamela-call'):null;
 if(tabs)tabs.onmessage=()=>convo?.endSession();
 window.addEventListener('pagehide',()=>convo?.endSession());
})();
