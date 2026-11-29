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
 .pam.live button{background:#b3261e;color:#fff}`;
 document.head.append(css);
 const bar=document.createElement('div');bar.className='pam';bar.setAttribute('role','region');bar.setAttribute('aria-label','Talk to Pamela');
 bar.innerHTML='<img src="/assets/pamela-avatar.webp" alt=""><span class="pam-text"><span class="pam-status">Pamela, ride assistant</span><span class="pam-say" aria-live="polite">Ask about a ride</span></span><button type="button">Talk to Pamela</button>';
 document.body.append(bar);
 const status=bar.querySelector('.pam-status'),say=bar.querySelector('.pam-say'),btn=bar.querySelector('button');
 const setStatus=t=>{status.textContent=t;};
 let convo=null,connecting=false;
 async function start(){
  if(convo){await convo.endSession();return;}
  if(connecting)return;
  connecting=true;setStatus('Connecting…');tabs?.postMessage('call');
  try{
   await navigator.mediaDevices.getUserMedia({audio:true});
   const r=await fetch('/api/voice-session/',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
   const d=await r.json();
   if(!r.ok)throw new Error(d.error);
   const {Conversation}=await import('https://cdn.jsdelivr.net/npm/@elevenlabs/client@0.16.0/+esm');
   convo=await Conversation.startSession({
    ...(d.conversation_token?{conversationToken:d.conversation_token}:{signedUrl:d.signed_url}),
    clientTools:{
     prepare_ride_request:p=>window.carePamela?.prefill(p)??JSON.stringify({success:false,message:'Form unavailable; ask them to call 214-566-3869.'}),
     submit_ride_request:p=>window.carePamela?.submitRequest(p)??JSON.stringify({sent:false,message:'Form unavailable; ask them to call 214-566-3869.'})
    },
    onConnect:()=>{setStatus('Listening');bar.classList.add('live');btn.textContent='End';},
    onDisconnect:()=>{convo=null;bar.classList.remove('live');setStatus('Conversation ended');btn.textContent='Talk to Pamela';},
    onModeChange:({mode})=>setStatus(mode==='speaking'?'Pamela is speaking':'Listening'),
    onMessage:({message,source})=>{if(source==='ai')say.textContent=message;},
    onError:()=>setStatus('Connection problem. Please call 214-566-3869.')
   });
  }catch(err){
   console.error('Pamela:',err);
   setStatus(err?.name==='NotAllowedError'?'Microphone access is needed to talk to Pamela':'Pamela isn’t available right now');
   say.textContent='You can call us at 214-566-3869.';
  }finally{connecting=false;}
 }
 btn.addEventListener('click',start);
 document.addEventListener('click',e=>{if(e.target.closest('.talk-pamela,.reception-launcher')){e.preventDefault();e.stopImmediatePropagation();start();}},true);
 // One live call per browser: a call starting in another tab ends this one.
 const tabs='BroadcastChannel' in window?new BroadcastChannel('pamela-call'):null;
 if(tabs)tabs.onmessage=()=>convo?.endSession();
 window.addEventListener('pagehide',()=>convo?.endSession());
})();
