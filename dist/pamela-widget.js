// Pamela through ElevenLabs' official player (tested phone audio). Our booking tools plug into it.
(function(){
 // Signed links are single-use: fetch a fresh one per page load and right after each call starts.
 async function signedUrl(){
  const r=await fetch('/api/voice-session/',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
  const d=await r.json().catch(()=>({}));if(!r.ok||!d.signed_url)throw new Error(d.error||'unavailable');
  return d.signed_url;
 }
 const w=document.createElement('elevenlabs-convai');
 w.setAttribute('variant','compact');w.setAttribute('avatar-image-url',location.origin+'/assets/pamela-avatar.webp');w.setAttribute('show-avatar-when-collapsed','true');w.setAttribute('placement','bottom-right');w.setAttribute('action-text','Talk to Pamela');w.setAttribute('start-call-text','Start conversation');
 // One live call per browser: starting a call in one tab hangs up any other tab's call (two calls fight over the speaker).
 const tabs='BroadcastChannel' in window?new BroadcastChannel('pamela-call'):null;
 tabs&&(tabs.onmessage=()=>{const b=[...(w.shadowRoot?.querySelectorAll('button')||[])].find(x=>/^end/i.test((x.textContent||'')+(x.getAttribute('aria-label')||'')));b&&b.click();});
 w.addEventListener('elevenlabs-convai:call',e=>{tabs?.postMessage('call');setTimeout(refresh,1500);e.detail.config.clientTools={
  prepare_ride_request:p=>window.carePamela?.prefill(p)??JSON.stringify({success:false,message:'Form unavailable; ask them to call 214-566-3869.'}),
  submit_ride_request:p=>window.carePamela?.submitRequest(p)??JSON.stringify({sent:false,message:'Form unavailable; ask them to call 214-566-3869.'})
 };});
 function open(){const bs=[...(w.shadowRoot?.querySelectorAll('button')||[])];const b=bs.find(x=>/start a call|call/i.test((x.textContent||'')+(x.getAttribute('aria-label')||'')))||bs[0];if(b)b.click();else location.href='tel:+12145663869';}
 const refresh=()=>signedUrl().then(u=>w.setAttribute('signed-url',u)).catch(()=>{});
 // shortcut: an unused link expires after ~15 min; refresh every 10 min while idle.
 refresh().then(()=>{document.body.append(w);setInterval(refresh,600000);});
 const s=document.createElement('script');s.src='https://unpkg.com/@elevenlabs/convai-widget-embed@0.25.2/dist/index.js';s.async=true;s.type='text/javascript';document.head.append(s);
 document.addEventListener('click',e=>{if(e.target.closest('.talk-pamela,.reception-launcher')){e.preventDefault();e.stopImmediatePropagation();open();}},true);
})();
