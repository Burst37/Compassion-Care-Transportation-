// Emails a ride request to the business via Resend, plus a branded receipt to the visitor when they give an email. Without RESEND_API_KEY it returns 503 and the page falls back to the visitor's email app.
const buckets=new Map();
const {rideReceived,esc}=require('../server/email-templates.cjs');
const ref=()=>'CCT-'+require('node:crypto').randomBytes(3).toString('hex').toUpperCase();
const FIELDS={'passenger-name':120,'contact-phone':40,service:80,pickup:300,destination:300,arrival:40,return:40,needs:1200,email:254,facility:160,role:120,lang:5};
const REQUIRED=['passenger-name','contact-phone','service','pickup','destination','arrival'];
function clean(body){
 const out={};
 for(const [k,max] of Object.entries(FIELDS)){const v=body?.[k];if(v==null||v==='')continue;if(typeof v!=='string'||v.length>max)return null;out[k]=v.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'').trim();}
 if(out.email&&!/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/.test(out.email))return null;
 if(REQUIRED.some(k=>!out[k])||!/\d{7}/.test(out['contact-phone'].replace(/\D/g,'')))return null;
 return out;
}
// Map form fields to the receipt template. Arrival is a datetime-local string (Central time, no zone).
function receipt(d,id){
 const t=new Date(d.arrival+'Z'),ok=!isNaN(t),f=o=>t.toLocaleString('en-US',{timeZone:'UTC',...o});
 return rideReceived({ref:id,name:d['passenger-name'],date:ok?f({weekday:'long',month:'long',day:'numeric'})+', arrive by '+f({hour:'numeric',minute:'2-digit'}):d.arrival,
  pickup:d.pickup,destination:d.destination,service:d.service,vehicle:/wheelchair/i.test(d.service)?'wheelchair':'',journey:d.return});
}
// Owner's copy: full request details (phone, needs, facility) above the receipt the client sees.
const officeCopy=(html,text)=>html.replace(/<body[^>]*>/,m=>m+'<div style="max-width:600px;margin:16px auto 0;padding:16px 20px;background:#fff8e1;border:1px solid #e6c65c;font:14px/1.6 Arial,sans-serif;color:#071b35"><b>Office copy</b><br>'+esc(text).replace(/\n/g,'<br>')+'</div>');
function summary(d,id){
 return ['Compassion Care Transport ride request '+id+(d.facility?' (facility referral)':''),
  'Name: '+d['passenger-name'],'Phone: '+d['contact-phone'],...(d.email?['Email: '+d.email]:[]),'Service: '+d.service,'Pickup: '+d.pickup,'Destination: '+d.destination,
  'Required arrival: '+d.arrival,'Journey: '+(d.return||'Not supplied'),'Access needs: '+(d.needs||'Not supplied'),
  ...(d.facility?['Facility: '+d.facility,'Referrer role: '+(d.role||'Not supplied')]:[]),
  ...(d.lang==='es'?['Language: Spanish']:[]),'','Sent from the website form. Call the visitor back to confirm.'].join('\n');
}
module.exports=async(req,res)=>{
 res.setHeader('Cache-Control','no-store');
 if(req.method!=='POST'){res.setHeader('Allow','POST');return res.status(405).json({error:'Use POST.'});}
 let valid=false;try{valid=new URL(req.headers.origin).host===req.headers.host;}catch{}
 if(!valid)return res.status(403).json({error:'Send the request from this website.'});
 const body=typeof req.body==='string'?(()=>{try{return JSON.parse(req.body)}catch{return null}})():req.body;
 if(body?.website)return res.json({ok:true}); // honeypot field filled: bot, drop silently
 const d=clean(body);
 if(!d)return res.status(400).json({error:'Please complete name, phone, pickup, destination and arrival.'});
 const key=process.env.RESEND_API_KEY;
 if(!key)return res.status(503).json({code:'EMAIL_NOT_CONFIGURED'});
 const now=Date.now(),ip=String(req.headers['x-forwarded-for']||'unknown').split(',')[0];
 if(buckets.size>10000)for(const [k,v]of buckets)if(v.until<now)buckets.delete(k);
 let b=buckets.get(ip);if(!b||b.until<now)b={count:0,until:now+3600000};
 buckets.set(ip,b);if(++b.count>5){res.setHeader('Retry-After','3600');return res.status(429).json({error:'Too many requests. Please call 214-566-3869.'});}
 const id=ref(),rc=receipt(d,id),from=process.env.RIDE_REQUEST_FROM||'Compassion Care Website <onboarding@resend.dev>',owner=process.env.RIDE_REQUEST_TO||'Compassioncaretransport@yahoo.com';
 const send=m=>fetch('https://api.resend.com/emails',{method:'POST',headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'},signal:AbortSignal.timeout(15000),body:JSON.stringify({from,...m})});
 try{
  // Owner record first: it must succeed. Branded receipt on top, full plain-text details as the text part.
  const r=await send({to:[owner],...(d.email?{reply_to:d.email}:{}),subject:'Ride request '+id+': '+d.service+' for '+d['passenger-name'],html:officeCopy(rc.html,summary(d,id)),text:summary(d,id)});
  if(!r.ok){console.error('Email provider failure',r.status);return res.status(502).json({code:'EMAIL_FAILED'});}
  // Client receipt is best effort: the request is already with the team. Needs a verified RIDE_REQUEST_FROM domain to reach outside addresses.
  let receiptSent=false;
  if(d.email){try{const c=await send({to:[d.email],reply_to:owner,subject:rc.subject+' ('+id+')',html:rc.html,text:rc.text});receiptSent=c.ok;if(!c.ok)console.error('Receipt failure',c.status);}catch{}}
  return res.json({ok:true,reference:id,receiptSent});
 }catch{return res.status(502).json({code:'EMAIL_FAILED'});}
};
module.exports.clean=clean;module.exports.ref=ref;module.exports.receipt=receipt;
