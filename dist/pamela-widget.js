// Pamela through ElevenLabs' official player (tested phone audio). Our booking tools plug into it.
(function(){
 const KEY='pamela-signed-url';
 async function signedUrl(){
  try{const c=JSON.parse(sessionStorage.getItem(KEY)||'null');if(c&&Date.now()-c.t<600000)return c.u;}catch{}
  const r=await fetch('/api/voice-session/',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
  const d=await r.json().catch(()=>({}));if(!r.ok||!d.signed_url)throw new Error(d.error||'unavailable');
  try{sessionStorage.setItem(KEY,JSON.stringify({u:d.signed_url,t:Date.now()}));}catch{}
  return d.signed_url;
 }
 const w=document.createElement('elevenlabs-convai');
 w.setAttribute('variant','compact');w.setAttribute('avatar-image-url',location.origin+'/assets/pamela-avatar.webp');w.setAttribute('show-avatar-when-collapsed','true');w.setAttribute('placement','bottom-right');w.setAttribute('action-text','Talk to Pamela');w.setAttribute('start-call-text','Start conversation');
 w.addEventListener('elevenlabs-convai:call',e=>{e.detail.config.clientTools={
  prepare_ride_request:p=>window.carePamela?.prefill(p)??JSON.stringify({success:false,message:'Form unavailable; ask them to call 214-566-3869.'}),
  submit_ride_request:p=>window.carePamela?.submitRequest(p)??JSON.stringify({sent:false,message:'Form unavailable; ask them to call 214-566-3869.'})
 };});
 function open(){const bs=[...(w.shadowRoot?.querySelectorAll('button')||[])];const b=bs.find(x=>/start a call|call/i.test((x.textContent||'')+(x.getAttribute('aria-label')||'')))||bs[0];if(b)b.click();else location.href='tel:+12145663869';}
 // shortcut: signed links last ~15 min; refreshed every 10 min while the page is open.
 const refresh=()=>signedUrl().then(u=>w.setAttribute('signed-url',u)).catch(()=>{});
 refresh().then(()=>{document.body.append(w);setInterval(()=>{sessionStorage.removeItem(KEY);refresh();},600000);});
 const s=document.createElement('script');s.src='https://unpkg.com/@elevenlabs/convai-widget-embed@0.25.2/dist/index.js';s.async=true;s.type='text/javascript';document.head.append(s);
 document.addEventListener('click',e=>{if(e.target.closest('.talk-pamela,.reception-launcher')){e.preventDefault();e.stopImmediatePropagation();open();}},true);
})();
