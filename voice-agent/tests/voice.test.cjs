const {test}=require('node:test'),assert=require('node:assert/strict');
const {JSDOM}=require('jsdom'),fs=require('node:fs');
const {mountAssistant}=require('../.test-voice.cjs');
function setup(options={}){
 const dom=new JSDOM(fs.readFileSync('../dist/index.html','utf8'),{url:'https://example.test/'});
 global.document=dom.window.document;global.window=dom.window;global.Event=dom.window.Event;
 global.Audio=class{paused=true;play(){this.paused=false;return Promise.resolve()}pause(){this.paused=true}addEventListener(){}};
 return mountAssistant(options);
}
const request=async()=>({ok:true,json:async()=>({signed_url:'wss://test.invalid'})});
test('permission failure stays explicit and never starts a device voice',async()=>{
 let starts=0;
 const a=setup({request:async()=>({ok:false,json:async()=>({error:'Pamela is temporarily unavailable.'})}),startSession:async()=>{starts++}});
 assert.equal(await a.connect(true),null);assert.equal(starts,0);
 assert.match(document.getElementById('voice-status').textContent,/unavailable/);
 assert.equal(document.getElementById('voice-toggle').getAttribute('aria-pressed'),'false');
 await a.end();
});
test('typed follow-ups share one session and do not open microphone',async()=>{
 const sent=[];let starts=0,opts;
 const a=setup({request,startSession:async o=>{starts++;opts=o;return{sendUserMessage:t=>sent.push(t),endSession:async()=>{},sendContextualUpdate(){}}}});
 for(const t of ['My mother needs dialysis rides.','She uses a wheelchair.']){
  document.getElementById('service-question').value=t;
  document.getElementById('service-help').dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));
  await new Promise(setImmediate);
 }
 assert.equal(starts,1);assert.equal(opts.textOnly,true);assert.equal(opts.overrides.conversation.textOnly,true);assert.deepEqual(sent,['My mother needs dialysis rides.','She uses a wheelchair.']);
 opts.onMessage({role:'agent',message:'Which days does she need transportation?',event_id:1});
 assert.match(document.querySelector('.care-conversation').textContent,/Which days/);
 await a.end();
});
test('cancelling a connection prevents late session resurrection',async()=>{
 let finish,ended=0;
 const a=setup({request,startSession:()=>new Promise(r=>{finish=r})});
 const connecting=a.connect(true);await new Promise(setImmediate);await a.end();
 finish({endSession:async()=>{ended++}});assert.equal(await connecting,null);assert.equal(ended,1);
 assert.equal(document.getElementById('voice-toggle').getAttribute('aria-pressed'),'false');
});
test('voice microphone mute and end use SDK controls',async()=>{
 let opts,muted=null,ended=0;
 const a=setup({request,startSession:async o=>{opts=o;return{setMicMuted:v=>muted=v,endSession:async()=>ended++,sendContextualUpdate(){}}}});
 await a.connect(true);assert.equal(opts.textOnly,false);
 [...document.querySelectorAll('button')].find(n=>n.textContent==='Mute microphone').click();
 assert.equal(muted,true);await a.end();assert.equal(ended,1);
});
test('ride prefill creates a local draft and never submits it',async()=>{
 const a=setup();let submissions=0;document.getElementById('ride-form').addEventListener('submit',()=>submissions++);
 const result=JSON.parse(a.prefill({name:'Test Rider',pickup:'Dallas',destination:'Clinic',service:'Wheelchair transportation',arrival:'2026-11-12T09:00',journey:'Return',needs:'Manual chair'}));
 assert.equal(result.success,true);assert.equal(submissions,0);assert.equal(document.getElementById('service').value,'Wheelchair transportation');
 assert.equal(document.getElementById('return').value,'Return ride needed');assert.equal(document.getElementById('email-request').hidden,true);
 assert.match(document.getElementById('request-status').textContent,/Nothing has been sent/);await a.end();
});
test('backend checks origin/method, keeps secret private, reports permission blocker',async()=>{
 process.env.ELEVENLABS_API_KEY='test-secret-never-public';
 const handler=require('../../dist/api/voice-session.js');
 const response=()=>({headers:{},setHeader(k,v){this.headers[k]=v},status(n){this.code=n;return this},json(v){this.body=v;return this}});
 let res=response();await handler({method:'GET',headers:{}},res);assert.equal(res.code,405);
 res=response();await handler({method:'POST',headers:{origin:'https://elsewhere.test',host:'example.test'}},res);assert.equal(res.code,403);
 const old=global.fetch;
 global.fetch=async(url,options)=>{assert.equal(options.headers['xi-api-key'],'test-secret-never-public');return{ok:!url.endsWith('/create'),status:401,json:async()=>url.endsWith('/create')?{detail:{status:'missing_permissions'}}:{agents:[]}}};
 res=response();await handler({method:'POST',headers:{origin:'https://example.test',host:'example.test'}},res);
 assert.equal(res.code,503);assert.equal(res.body.code,'VOICE_PERMISSION_REQUIRED');assert.ok(!JSON.stringify(res.body).includes('test-secret'));
 global.fetch=old;delete process.env.ELEVENLABS_API_KEY;
});
test('voice booking sends only after confirmation, with a complete future trip',async()=>{
 const calls=[];const a=setup({request:async(url,o)=>{calls.push([url,JSON.parse(o.body)]);return {ok:true,json:async()=>({ok:true})};}});
 assert.equal(JSON.parse(await a.submitRequest({})).sent,false);
 assert.equal(JSON.parse(await a.submitRequest({confirmed:true})).sent,false);assert.equal(calls.length,0);
 a.prefill({name:'Test Rider',phone:'214-555-0100',pickup:'Dallas',destination:'Clinic',service:'Wheelchair transportation',arrival:'2031-01-02T09:00'});
 const r=JSON.parse(await a.submitRequest({confirmed:true}));
 assert.equal(r.sent,true);assert.equal(calls[0][0],'/api/ride-request/');assert.equal(calls[0][1]['passenger-name'],'Test Rider');await a.end();
});
test('voice booking can carry the trip details itself',async()=>{
 const calls=[];const a=setup({request:async(url,o)=>{calls.push(JSON.parse(o.body));return {ok:true,json:async()=>({ok:true})};}});
 const r=JSON.parse(await a.submitRequest({confirmed:true,name:'Lisa Carver',phone:'972-555-0184',service:'Hospital discharges',pickup:'Baylor University Medical Center',destination:'Garland',arrival:'2031-01-02T11:00'}));
 assert.equal(r.sent,true);assert.equal(calls[0].pickup,'Baylor University Medical Center');await a.end();
});
