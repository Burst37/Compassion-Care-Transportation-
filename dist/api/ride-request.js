// Emails a ride request to the business via Resend. Without RESEND_API_KEY it returns 503 and the page falls back to the visitor's email app.
const buckets=new Map();
const ref=()=>'CCT-'+require('node:crypto').randomBytes(3).toString('hex').toUpperCase();
const FIELDS={'passenger-name':120,'contact-phone':40,service:80,pickup:300,destination:300,arrival:40,return:40,needs:1200,facility:160,role:120,lang:5};
const REQUIRED=['passenger-name','contact-phone','service','pickup','destination','arrival'];
function clean(body){
 const out={};
 for(const [k,max] of Object.entries(FIELDS)){const v=body?.[k];if(v==null||v==='')continue;if(typeof v!=='string'||v.length>max)return null;out[k]=v.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'').trim();}
 if(REQUIRED.some(k=>!out[k])||!/\d{7}/.test(out['contact-phone'].replace(/\D/g,'')))return null;
 return out;
}
function summary(d,id){
 return ['Compassion Care Transport ride request '+id+(d.facility?' (facility referral)':''),
  'Name: '+d['passenger-name'],'Phone: '+d['contact-phone'],'Service: '+d.service,'Pickup: '+d.pickup,'Destination: '+d.destination,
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
 const id=ref();
 try{
  const r=await fetch('https://api.resend.com/emails',{method:'POST',headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'},signal:AbortSignal.timeout(15000),
   body:JSON.stringify({from:process.env.RIDE_REQUEST_FROM||'Compassion Care Website <onboarding@resend.dev>',to:[process.env.RIDE_REQUEST_TO||'Compassioncaretransport@yahoo.com'],
    subject:'Ride request '+id+': '+d.service+' for '+d['passenger-name'],text:summary(d,id)})});
  if(!r.ok){console.error('Email provider failure',r.status);return res.status(502).json({code:'EMAIL_FAILED'});}
  return res.json({ok:true,reference:id});
 }catch{return res.status(502).json({code:'EMAIL_FAILED'});}
};
module.exports.clean=clean;module.exports.ref=ref;
