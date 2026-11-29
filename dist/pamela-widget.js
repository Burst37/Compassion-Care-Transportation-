// Pamela voice, same recipe as the working Brooks Insurance site: mic first, then a WebRTC session
// with the same ElevenLabs client version (0.16.0). Our ride tools plug in as client tools.
(function(){
 const css=document.createElement('style');css.textContent=`
 .pam{position:fixed;right:16px;bottom:16px;z-index:60;display:flex;align-items:center;gap:var(--space-sm);max-width:min(420px,calc(100vw - 32px));padding:var(--space-xs) var(--space-sm) var(--space-xs) var(--space-xs);border-radius:var(--radius-pill);background:var(--color-paper);color:var(--color-ink);box-shadow:0 8px 32px #01285740;font:500 15px/1.35 var(--font-body)}
 .pam img{width:44px;height:44px;border-radius:50%;flex:none}
 .pam-text{display:flex;flex-direction:column;min-width:0}
 .pam-status{font-size:13px;color:var(--color-muted)}
 .pam-say{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
 .pam button{flex:none;min-height:44px;padding:0 var(--space-md);border:0;border-radius:var(--radius-pill);background:var(--color-accent);color:var(--color-accent-ink);font:inherit;cursor:pointer}
 .pam.off:not(.live){opacity:0;transform:translateY(16px);pointer-events:none}
 .pam{transition:opacity .2s,transform .2s}
 .pam.live button{background:#b3261e;color:#fff}`;
 document.head.append(css);
 const bar=document.createElement('div');bar.className='pam';bar.setAttribute('role','region');bar.setAttribute('aria-label','Talk to Pamela');
 bar.innerHTML='<img src="/assets/pamela-avatar.webp" alt=""><span class="pam-text"><span class="pam-status">Pamela, ride assistant</span><span class="pam-say" aria-live="polite">Ask about a ride</span></span><button type="button">Talk to Pamela</button>';
 document.body.append(bar);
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
 let convo=null,connecting=false;
 async function start(){
  if(convo){await convo.endSession();return;}
  if(connecting)return;
  connecting=true;setStatus('Connecting…');tabs?.postMessage('call');
  try{
   quiet();
   (await navigator.mediaDevices.getUserMedia({audio:true})).getTracks().forEach(t=>t.stop()); // permission only: a held stream keeps the mic busy after the call
   const {Conversation}=await import('https://cdn.jsdelivr.net/npm/@elevenlabs/client@0.16.0/+esm');
   convo=await Conversation.startSession({
    agentId:'agent_3901m8a0nma4fx9ahk0cvb4kaj8v', // public agent, allowed only from this site's address (ElevenLabs allowlist)
    clientTools:{
     prepare_ride_request:p=>prefill(p),
     submit_ride_request:p=>submitRequest(p)
    },
    onConnect:()=>{setStatus('Listening');bar.classList.add('live');btn.textContent='End';},
    onDisconnect:()=>{convo=null;resume();bar.classList.remove('live');setStatus('Conversation ended');btn.textContent='Talk to Pamela';},
    onModeChange:({mode})=>setStatus(mode==='speaking'?'Pamela is speaking':'Listening'),
    onMessage:({message,source})=>{if(source==='ai')say.textContent=message;},
    onError:()=>setStatus('Connection problem. Please call 214-566-3869.')
   });
   convo.setVolume({volume:0.25}); // her voice renders ~8 dB hotter than a normal speaking level
  }catch(err){
   console.error('Pamela:',err);
   setStatus(err?.name==='NotAllowedError'?'Microphone access is needed to talk to Pamela':'Pamela isn’t available right now');
   say.textContent='You can call us at 214-566-3869.';
  }finally{connecting=false;if(!convo)resume();}
 }
 btn.addEventListener('click',start);
 document.addEventListener('click',e=>{if(e.target.closest('.talk-pamela,.reception-launcher')){e.preventDefault();e.stopImmediatePropagation();start();}},true);
 // One live call per browser: a call starting in another tab ends this one.
 const tabs='BroadcastChannel' in window?new BroadcastChannel('pamela-call'):null;
 if(tabs)tabs.onmessage=()=>convo?.endSession();
 window.addEventListener('pagehide',()=>convo?.endSession());
 // Like Brooks: the floating bar only appears once the hero's own Talk to Pamela button is off screen.
 const hero=document.querySelector('.talk-pamela');
 if(hero&&'IntersectionObserver' in window){bar.classList.add('off');new IntersectionObserver(([e])=>bar.classList.toggle('off',e.isIntersecting)).observe(hero);}
})();
