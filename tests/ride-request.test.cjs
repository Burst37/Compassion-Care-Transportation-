const test=require('node:test');const assert=require('node:assert/strict');
const handler=require('../dist/api/ride-request.js');
const ok={'passenger-name':'Ann Lee','contact-phone':'214-555-0100',service:'Wheelchair transportation',pickup:'1 Main St, Dallas',destination:'Clinic',arrival:'2030-01-01T09:00'};
function call(body,{method='POST',origin='https://site.test'}={}){
 return new Promise(done=>{const res={code:200,headers:{},setHeader(k,v){this.headers[k]=v},status(c){this.code=c;return this},json(b){done({code:this.code,body:b})}};
  handler({method,headers:{origin,host:'site.test'},body},res);});
}
test('rejects wrong method, foreign origin and incomplete data',async()=>{
 assert.equal((await call(ok,{method:'GET'})).code,405);
 assert.equal((await call(ok,{origin:'https://evil.test'})).code,403);
 assert.equal((await call({...ok,pickup:''})).code,400);
 assert.equal((await call({...ok,'contact-phone':'abc'})).code,400);
 assert.equal((await call({...ok,needs:'x'.repeat(5000)})).code,400);
});
test('honeypot is dropped silently and missing key falls back',async()=>{
 delete process.env.RESEND_API_KEY;
 assert.deepEqual((await call({...ok,website:'spam'})).body,{ok:true});
 assert.equal((await call(ok)).code,503);
});
test('sends one email to the business when configured',async()=>{
 process.env.RESEND_API_KEY='test';let sent;
 global.fetch=async(url,opts)=>{sent={url,body:JSON.parse(opts.body)};return {ok:true};};
 const r=await call({...ok,facility:'Sunrise Care',role:'Case manager'});
 assert.equal(r.code,200);assert.equal(sent.url,'https://api.resend.com/emails');
 assert.deepEqual(sent.body.to,['Compassioncaretransport@yahoo.com']);
 assert.match(sent.body.text,/Facility: Sunrise Care/);
 assert.match(r.body.reference,/^CCT-[0-9A-F]{6}$/);assert.match(sent.body.subject,new RegExp(r.body.reference));
 delete process.env.RESEND_API_KEY;
});
test('sends office copy to owner and branded receipt to the client',async()=>{
 process.env.RESEND_API_KEY='test';const sent=[];
 global.fetch=async(url,opts)=>{sent.push(JSON.parse(opts.body));return {ok:true};};
 const r=await call({...ok,email:'ann@example.com',return:'Return ride needed',needs:'Uses a walker'});
 assert.equal(r.code,200);assert.equal(r.body.receiptSent,true);assert.equal(sent.length,2);
 const [owner,client]=sent;
 assert.deepEqual(owner.to,['Compassioncaretransport@yahoo.com']);assert.equal(owner.reply_to,'ann@example.com');
 assert.match(owner.html,/Office copy[\s\S]*Uses a walker[\s\S]*We have your ride request/);
 assert.deepEqual(client.to,['ann@example.com']);assert.match(client.html,new RegExp(r.body.reference));
 assert.match(client.html,/Tuesday, January 1, arrive by 9:00 AM/);assert.match(client.html,/Wheelchair-equipped van/);
 assert.doesNotMatch(client.html,/Uses a walker/); // access needs stay off the client copy
 assert.equal((await call({...ok,email:'not-an-email'})).code,400);
 delete process.env.RESEND_API_KEY;
});
test('client receipt failure does not fail the request',async()=>{
 process.env.RESEND_API_KEY='test';let n=0;
 global.fetch=async()=>({ok:++n===1,status:403});
 const r=await call({...ok,email:'ann@example.com'});
 assert.equal(r.code,200);assert.equal(r.body.receiptSent,false);
 delete process.env.RESEND_API_KEY;
});
