const config=require('../server/agent-config.cjs');
const buckets=new Map();
let pending;
class ProviderError extends Error { constructor(status,code){super(code);this.status=status;} }
async function provider(path,key,body){
 const r=await fetch('https://api.elevenlabs.io'+path,{method:body?'POST':'GET',headers:{'xi-api-key':key,'Content-Type':'application/json'},...(body?{body:JSON.stringify(body)}:{}),signal:AbortSignal.timeout(20000)});
 const d=await r.json();
 if(!r.ok){console.error('Voice provider failure',r.status,d.detail?.status||d.detail?.code||'unknown');throw new ProviderError(r.status,d.detail?.status||d.detail?.code||'provider_error');}
 return d;
}
async function provision(key){
 const list=await provider('/v1/convai/agents?page_size=100',key);
 const found=list.agents?.find(a=>a.name===config.name);
 if(found)return found.agent_id;
 return (await provider('/v1/convai/agents/create',key,config)).agent_id;
}
module.exports=async(req,res)=>{
 res.setHeader('Cache-Control','no-store');res.setHeader('X-Content-Type-Options','nosniff');
 if(req.method!=='POST'){res.setHeader('Allow','POST');return res.status(405).json({error:'Use POST.'});}
 let valid=false;try{valid=new URL(req.headers.origin).host===req.headers.host;}catch{}
 if(!valid)return res.status(403).json({error:'Open the assistant from this website.'});
 const key=process.env.ELEVENLABS_API_KEY;
 if(!key)return res.status(503).json({code:'VOICE_NOT_CONFIGURED',error:'The assistant is not connected yet. Please call 214-566-3869.'});
 const now=Date.now(),ip=String(req.headers['x-forwarded-for']||'unknown').split(',')[0];
 if(buckets.size>10000)for(const [k,v]of buckets)if(v.until<now)buckets.delete(k);
 let bucket=buckets.get(ip);if(!bucket||bucket.until<now)bucket={count:0,until:now+600000};
 buckets.set(ip,bucket);if(++bucket.count>10){res.setHeader('Retry-After','600');return res.status(429).json({error:'Please wait a few minutes, or call 214-566-3869.'});}
 try{
  pending ||= provision(key).catch(e=>{pending=null;throw e;});
  const agentId=await pending;
  const id=encodeURIComponent(agentId);
  // WebRTC token for voice (native call audio on phones); signed URL for typed chat.
  const [data,rtc]=await Promise.all([provider('/v1/convai/conversation/get-signed-url?agent_id='+id,key),provider('/v1/convai/conversation/token?agent_id='+id+'&source=js_sdk&version=0.16.0',key).catch(()=>({}))]);
  if(typeof data.signed_url!=='string')throw new Error('Missing signed URL');
  return res.json({signed_url:data.signed_url,...(typeof rtc.token==='string'?{conversation_token:rtc.token}:{})});
 }catch(e){
  const permissions=e.message==='missing_permissions'||e.message==='unauthorized';
  return res.status(503).json({code:permissions?'VOICE_PERMISSION_REQUIRED':'VOICE_UNAVAILABLE',error:'Pamela is temporarily unavailable. Please call 214-566-3869 or use the ride request form.'});
 }
};
