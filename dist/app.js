const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let careLenis=null,careRaf=0;
const careScrollTick=time=>careLenis?.raf(time*1000);
function configureSmoothScroll(){
 if(careLenis){window.gsap?.ticker.remove(careScrollTick);cancelAnimationFrame(careRaf);careLenis.destroy();careLenis=null;}
 if(reduced.matches||!window.Lenis)return;
 careLenis=new Lenis({duration:1.18,smoothWheel:true,syncTouch:false,anchors:false,prevent:node=>Boolean(node.closest('#reception-panel,textarea,select,.service-index'))});
 if(window.ScrollTrigger)careLenis.on('scroll',ScrollTrigger.update);
 if(window.gsap){gsap.ticker.add(careScrollTick);gsap.ticker.lagSmoothing(0);}
 else{const tick=time=>{careLenis?.raf(time);careRaf=requestAnimationFrame(tick);};careRaf=requestAnimationFrame(tick);}
}
configureSmoothScroll();reduced.addEventListener('change',configureSmoothScroll);
document.addEventListener('click',event=>{
 const link=event.target.closest('a[href]');if(!link||event.defaultPrevented||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
 const url=new URL(link.href,location.href);if(url.origin!==location.origin||url.pathname!==location.pathname||!url.hash)return;
 let target;try{target=document.querySelector(url.hash);}catch{return;}if(!target)return;
 if(link.classList.contains('recap-link')){const details=target.querySelector('.service-disclosure');if(details)details.open=true;target.querySelector('summary')?.focus({preventScroll:true});window.ScrollTrigger?.refresh();}
 if(!careLenis)return;
 event.preventDefault();history.replaceState(null,'',url.hash);careLenis.scrollTo(target,{offset:target.classList.contains('service-chapter')?-104:-24,duration:1.25});
});
let paused=reduced.matches;
let activeFilm=null;
const films=[...document.querySelectorAll('[data-film]')];
const story=document.querySelector('[data-story]');
let storyVisible=false,storyEnded=false;
function syncStory(){if(!story)return;if(storyVisible&&!paused&&!reduced.matches&&!document.hidden&&!storyEnded){story.muted=true;story.play().catch(()=>{});}else story.pause();}
if(story){new IntersectionObserver(entries=>{storyVisible=entries[0].isIntersecting;syncStory();},{threshold:.5}).observe(story);story.addEventListener('ended',()=>{storyEnded=true;});}

function sync(frame){const v=frame.querySelector('video');if(!v)return;const run=frame===activeFilm&&frame.dataset.visible==='true'&&!paused&&!reduced.matches&&!document.hidden;if(run){if(!v.src)v.src=v.dataset.video;v.muted=true;v.play().catch(()=>{});}else v.pause();}
const observer=new IntersectionObserver(entries=>{entries.forEach(e=>{e.target.dataset.visible=String(e.isIntersecting);e.target.dataset.ratio=String(e.intersectionRatio);});activeFilm=films.filter(f=>f.dataset.visible==='true').sort((a,b)=>Number(b.dataset.ratio||0)-Number(a.dataset.ratio||0))[0]||null;films.forEach(sync);},{threshold:[0,.15,.4,.6,.8,1]});
films.forEach(frame=>{observer.observe(frame);const v=frame.querySelector('video');v?.addEventListener('playing',()=>v.classList.add('ready'));v?.addEventListener('error',()=>v.classList.remove('ready'));});
function updateMotion(){document.querySelectorAll('.motion-toggle').forEach(b=>{b.textContent=paused?'Play films':'Pause films';b.setAttribute('aria-pressed',String(paused));});films.forEach(sync);syncStory();}
document.querySelectorAll('.motion-toggle').forEach(b=>b.addEventListener('click',()=>{paused=!paused;updateMotion();}));
reduced.addEventListener('change',()=>{paused=reduced.matches;updateMotion();});
document.addEventListener('visibilitychange',()=>{films.forEach(sync);syncStory();});
updateMotion();
document.querySelectorAll('.request-service').forEach(a=>a.addEventListener('click',()=>{const service=document.querySelector('#service');if(service)service.value=a.dataset.service;else sessionStorage.setItem('requested-service',a.dataset.service);}));
const service=document.querySelector('#service');if(service){const prior=sessionStorage.getItem('requested-service');if(prior){service.value=prior;sessionStorage.removeItem('requested-service');}}
document.querySelector('#ride-form')?.addEventListener('submit',async e=>{
 e.preventDefault();const form=e.currentTarget;if(!form.reportValidity())return;
 const es=document.documentElement.lang==='es',status=document.querySelector('#request-status');
 const d=new FormData(form),arrival=new Date(d.get('arrival'));
 if(arrival<=new Date()){status.textContent=es?'Elija una hora de llegada futura.':'Please choose a future arrival time.';return;}
 const text=['Compassion Care Transport ride request','Name: '+d.get('passenger-name'),'Phone: '+d.get('contact-phone'),d.get('service'),'Pickup: '+d.get('pickup'),'Destination: '+d.get('destination'),'Required arrival: '+d.get('arrival'),'Journey: '+d.get('return'),'Access needs: '+(d.get('needs')||'Not supplied'),...(d.get('facility')?['Facility: '+d.get('facility'),'Role: '+(d.get('role')||'')]:[])].join('\n');
 const button=form.querySelector('button[type=submit]');button.disabled=true;status.textContent=es?'Enviando…':'Sending…';
 try{
  const r=await fetch('/api/ride-request/',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...Object.fromEntries(d),lang:es?'es':'en'})});
  if(r.ok){const j=await r.json().catch(()=>({})),ref=j.reference||'';form.reset();window.va?.('event',{name:'ride_request_sent'});status.textContent=(ref?(es?'Referencia '+ref+'. ':'Reference '+ref+'. '):'')+(es?'Solicitud enviada. Nuestro equipo le llamará para confirmar. Su viaje se confirma solo cuando el equipo responde.':'Request sent. Our team will call you to confirm. Your ride is confirmed only after the team responds.')+(j.receiptSent?(es?' Le enviamos un recibo por correo.':' A receipt is on its way to your email.'):'');return;}
 }catch{}finally{button.disabled=false;}
 document.querySelector('#request-summary').textContent=text;document.querySelector('#request-summary').hidden=false;
 const email=document.querySelector('#email-request');email.href='mailto:Compassioncaretransport@yahoo.com?subject='+encodeURIComponent('Ride request — '+d.get('service'))+'&body='+encodeURIComponent(text);email.hidden=false;
 status.textContent=es?'Revise sus datos y toque Enviar por correo, o llame al 214-566-3869.':'Review your details below, then tap Email this request to send from your email app. Your ride is confirmed only after our team responds. You can also call 214-566-3869.';
});
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="tel:"]');if(a)window.va?.('event',{name:'call_click'});});
const onScreen=el=>{const e=typeof el==='string'?document.querySelector(el):el;return !!e&&e.getBoundingClientRect().top<innerHeight*.9;};
const revealOn=(el,start)=>onScreen(el)?{delay:.1}:{scrollTrigger:{trigger:el,start,once:true}};
if(window.gsap&&window.ScrollTrigger){
  gsap.registerPlugin(ScrollTrigger);
  const media=gsap.matchMedia();
  media.add('(prefers-reduced-motion: no-preference)',()=>{
    document.querySelectorAll('.mission h2,.section-intro h2,.planning h2,.questions h2,.request h2').forEach(el=>gsap.from(el,{y:52,opacity:0,duration:.95,ease:'expo.out',...revealOn(el,'clamp(top 92%)'),clearProps:'transform,opacity'}));
    document.querySelectorAll('.service-heading').forEach(el=>gsap.from(el,{opacity:0,y:48,duration:.95,ease:'power3.out',...revealOn(el,'clamp(top 94%)'),clearProps:'transform,opacity'}));
  });
  media.add('(min-width: 961px) and (prefers-reduced-motion: no-preference)',()=>{
    document.querySelectorAll('.hero-backdrop .film-video').forEach(el=>gsap.fromTo(el,{yPercent:-3,scale:1.08},{yPercent:3,scale:1.08,ease:'none',scrollTrigger:{trigger:el.closest('.service-chapter,.cinema-hero'),start:'top bottom',end:'bottom top',scrub:1.1}}));
  });
  document.querySelectorAll('.service-disclosure').forEach(el=>el.addEventListener('toggle',()=>{
    if(el.open&&!reduced.matches)gsap.from(el.querySelector('.service-detail'),{opacity:0,y:12,duration:.3,ease:'power2.out',clearProps:'all'});
    ScrollTrigger.refresh();
  }));
  document.fonts.ready.then(()=>ScrollTrigger.refresh());
}
const menuToggle=document.querySelector('.menu-toggle');
function closeMenu(){document.querySelector('.site-header')?.classList.remove('menu-open');menuToggle?.setAttribute('aria-expanded','false');}
menuToggle?.addEventListener('click',()=>{const open=menuToggle.getAttribute('aria-expanded')!=='true';menuToggle.setAttribute('aria-expanded',String(open));document.querySelector('.site-header').classList.toggle('menu-open',open);});
document.querySelectorAll('#main-navigation a').forEach(a=>a.addEventListener('click',closeMenu));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menuToggle?.getAttribute('aria-expanded')==='true'){closeMenu();menuToggle.focus();}});
const chapterObserver=new IntersectionObserver(entries=>{const candidates=entries.filter(e=>e.isIntersecting).sort((a,b)=>b.intersectionRatio-a.intersectionRatio);if(!candidates.length)return;const active=candidates[0].target.id.replace('service-','');document.querySelectorAll('.service-index a').forEach(a=>{if(a.dataset.chapter===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});},{rootMargin:'-20% 0px -30% 0px',threshold:[0,.2,.5]});
document.querySelectorAll('.service-chapter').forEach(el=>chapterObserver.observe(el));
const reception=document.querySelector('#reception-panel');document.querySelector('.reception-launcher')?.addEventListener('click',()=>{reception.showModal();const vt=document.getElementById('voice-toggle');if(vt&&vt.getAttribute('aria-pressed')!=='true'&&/Start/i.test(vt.textContent))vt.click();});document.querySelector('.reception-close')?.addEventListener('click',()=>reception.close());document.querySelectorAll('.reception-action').forEach(a=>a.addEventListener('click',()=>reception.close()));reception?.addEventListener('click',e=>{if(e.target===reception){const r=reception.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)reception.close();}});
document.querySelector('.reception-launcher')?.addEventListener('click',()=>careLenis?.stop());reception?.addEventListener('close',()=>careLenis?.start());
let assistantService=(window.compassionCareServices||[]).find(s=>location.pathname.includes(s.slug))?.key||null;
const assistantDock=document.querySelector('#assistant-dock');
function showAssistantDock(){if(!assistantDock)return;try{if(assistantDock.showPopover){if(!assistantDock.matches(':popover-open'))assistantDock.showPopover();}else assistantDock.removeAttribute('popover');}catch{assistantDock.removeAttribute('popover');}}
if(assistantDock){document.body.append(assistantDock);showAssistantDock();}
document.querySelector('.reception-launcher')?.addEventListener('click',()=>{assistantService=document.querySelector('.service-index a[aria-current="location"]')?.dataset.chapter||assistantService;try{if(assistantDock?.matches(':popover-open'))assistantDock.hidePopover();}catch{}});
reception?.addEventListener('close',showAssistantDock);
document.querySelectorAll('[data-question]').forEach(button=>button.addEventListener('click',()=>{document.querySelector('#service-question').value=button.dataset.question;document.querySelector('#service-help').requestSubmit();}));

// Staggered content reveals connect the cinematic service chapters.
if(window.gsap&&window.ScrollTrigger){
 const motion=gsap.matchMedia();
 motion.add('(prefers-reduced-motion: no-preference)',()=>{
  gsap.from('.hero-copy .eyebrow,.hero-copy h1,.hero-copy .lead,.hero-copy .actions',{opacity:0,y:36,stagger:.13,duration:1.05,ease:'power3.out',delay:.12,clearProps:'transform,opacity'});
  const groups=[['.mission .container','.mission p'],['.area-section .container','.area-section .eyebrow,.area-section h2,.area-section .lead,.area-section p:not(.lead):not(.eyebrow)'],['.planning-grid','.planning dl>div'],['.questions','.questions details'],['.request-grid','.request form'],['.story','.story .section-intro p,.story .story-video,.story>.caption,.story>.button'],['.footer','.footer>div,.footer>.caption'],['.service-page','.service-page>nav,.service-page>.eyebrow,.service-page>h1,.service-page>.lead']];
  groups.forEach(([trigger,selector])=>{const elements=document.querySelectorAll(selector);if(!elements.length)return;gsap.from(elements,{opacity:0,y:38,stagger:.12,duration:.9,ease:'power3.out',...revealOn(trigger,'clamp(top 88%)'),clearProps:'transform,opacity'});});
  document.querySelectorAll('.service-page section').forEach(el=>gsap.from(el,{opacity:0,y:32,duration:.85,ease:'power2.out',...revealOn(el,'clamp(top 90%)'),clearProps:'transform,opacity'}));
 });
}

if(window.gsap&&window.ScrollTrigger){
 const knowledgeMotion=gsap.matchMedia();
 knowledgeMotion.add('(prefers-reduced-motion: no-preference)',()=>{
  const revealed=new WeakSet();
  function revealKnowledge(container){container.querySelectorAll('.education-intro,.education-card,.education-faq,.education-confirm,.education-sources').forEach((el,index)=>{if(revealed.has(el))return;revealed.add(el);gsap.from(el,{opacity:0,y:28,duration:.75,delay:Math.min(index,2)*.06,ease:'power3.out',...revealOn(el,'clamp(top 95%)'),clearProps:'opacity,transform'});});ScrollTrigger.refresh();}
  document.querySelectorAll('.service-disclosure').forEach(details=>details.addEventListener('toggle',()=>{if(details.open)revealKnowledge(details);}));
  document.querySelectorAll('.service-page .service-education').forEach(revealKnowledge);
 });
}

(function(){try{const s=document.createElement('style');s.textContent=
'#reception-panel .voice-controls button:not(#voice-toggle),#reception-panel>p:not(#voice-status):not(.caption),#reception-panel .care-conversation+*~.caption:not(#voice-status),#assistant-suggestions,#reception-panel .reception-action:not([href^="tel"]),#service-help label,#assistant-sources,#service-answer-link{display:none!important}'+
'#reception-panel .voice-controls{display:flex;justify-content:center;margin:12px 0}'+
'#voice-toggle{width:88px;height:88px;border-radius:50%;padding:0;font-size:0!important;line-height:0;display:flex;align-items:center;justify-content:center}'+
'#voice-toggle::before{content:"🎤";font-size:36px;line-height:1}'+
'#voice-toggle[aria-pressed="true"]{background:#b3261e;box-shadow:0 0 0 8px rgba(179,38,30,.25)}'+
'#voice-toggle[aria-pressed="true"]::before{content:"⏹"}'+
'#voice-status{text-align:center}';
document.head.appendChild(s);
const t=document.getElementById('voice-toggle');if(t){t.setAttribute('aria-label',document.documentElement.lang==='es'?'Hable con Pamela. Toque para iniciar o detener.':'Talk with Pamela. Tap to start or stop.');}
const q=document.getElementById('service-question');if(q)q.placeholder=document.documentElement.lang==='es'?'O escriba aquí…':'Or type here…';
const b=document.querySelector('#service-help button[type=submit]');if(b)b.textContent=document.documentElement.lang==='es'?'Enviar':'Send';}catch(e){}})();

// Chapter transitions: each film opens from a framed window as it scrolls in and recedes as the next arrives.
// clip-path + transform/opacity only; reduced-motion users get the static page.
if(window.gsap&&window.ScrollTrigger){
 gsap.matchMedia().add({desk:'(min-width: 961px) and (prefers-reduced-motion: no-preference)',mob:'(max-width: 960px) and (prefers-reduced-motion: no-preference)'},ctx=>{
  const k=ctx.conditions.desk?1:.6;
  document.querySelectorAll('.service-chapter').forEach(ch=>{
   const film=ch.querySelector('summary .film');if(!film)return;
   const media=film.querySelectorAll('img,video');
   gsap.timeline({scrollTrigger:{trigger:ch,start:'top bottom',end:'top 30%',scrub:.8}})
    .fromTo(film,{clipPath:`inset(${16*k}% ${12*k}% ${16*k}% ${12*k}% round 28px)`},{clipPath:'inset(0% 0% 0% 0% round 12px)',ease:'none'},0)
    .fromTo(media,{scale:1+.22*k},{scale:1.02,ease:'none'},0);
   gsap.timeline({scrollTrigger:{trigger:ch,start:'bottom 70%',end:'bottom top',scrub:.8}})
    .to(film,{scale:1-.06*k,opacity:.35,ease:'none'},0);
  });
 });
}
// Failsafe: a reveal that never fired (missed trigger, restored scroll, back/forward cache) must not leave on-screen content invisible.
function unstickReveals(){if(!window.gsap)return;document.querySelectorAll('main [style*="opacity"],footer [style*="opacity"]').forEach(el=>{if(!gsap.isTweening(el)&&getComputedStyle(el).opacity==='0'&&onScreen(el))gsap.set(el,{clearProps:'opacity,transform'});});}
addEventListener('load',()=>setTimeout(unstickReveals,1600));
addEventListener('pageshow',e=>{if(e.persisted){window.ScrollTrigger?.refresh();setTimeout(unstickReveals,600);}});
let unstickTimer;addEventListener('scroll',()=>{clearTimeout(unstickTimer);unstickTimer=setTimeout(unstickReveals,700);},{passive:true});
document.querySelector('.talk-pamela')?.addEventListener('click',()=>document.querySelector('.reception-launcher')?.click());
