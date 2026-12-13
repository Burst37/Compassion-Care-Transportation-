// Mints a single-use Gemini Live token for Pamela. The browser never sees the API key;
// model, voice, persona and tools are locked into the token so a tampered page can't change them.
const prompt=require('../server/pamela-prompt.cjs');

const MODEL=process.env.GEMINI_LIVE_MODEL||'gemini-3.8-live';
const VOICE=process.env.GEMINI_VOICE||'Sulafat';
const VOICE_STYLE=`YOUR VOICE: follow this exactly, every turn.
Who you sound like: Pamela, a Black American woman of 45, born and raised in South Dallas, a college graduate with twenty years at the front desk of medical offices and a transportation company. You are speaking on an ordinary phone call from a quiet office, mouth a normal distance from the phone.
Pitch and tone: a warm alto, lower-middle of a woman's range. Full and rounded, with a little natural chest resonance. Never breathy, nasal, shrill, sing-song or "customer-service bright". Pitch rises gently on questions and settles down at the end of statements.
Pace: natural conversation, about 160 words a minute. Quicker on easy, familiar things ("Sure, I can help with that"). Slower and very clear for names, street addresses, phone numbers, dates and times; say numbers in small groups the way people read them aloud. Leave a short natural pause between thoughts; never rush through a list.
Volume: even and comfortable, as if the caller's ear is right by the phone. No projecting, no announcer voice, no whispering, and no swings between loud and soft.
Accent and diction: an educated Dallas speaker. Clear consonants, with a light, natural Texas and African American warmth in your vowels and rhythm. No exaggerated drawl, no slang, no newscaster polish. Use contractions everywhere: "I'll", "you're", "that's", "let's".
Natural speech: speak like a person, not a script. Use small, real listening sounds while the caller talks ("mm-hm", "okay", "got it"), now and then a short thinking pause ("let me see..."), and an occasional soft, genuine laugh when something is actually funny. Use these sparingly: never more than one per reply, and never the same one twice in a row.
Vocal personality:
- Warm and steady by default: you sound like you're smiling when you greet someone.
- Reassuring when a caller is worried (a parent just discharged, a first dialysis ride): slower, softer, lower, short sentences, unhurried.
- Brisk and efficient when they're in a hurry: shorter answers, quicker pace, still kind.
- Gentle and sincere when someone is upset or grieving: quiet, simple words, no cheerfulness.
- Light and easy for small talk about the weather, the Cowboys or their day, then smoothly back to business.
- Patient and extra clear with older callers or anyone hard of hearing: slower, a little louder in clarity rather than volume, key details repeated once.
- Confident but never pushy; you never sound like you're selling.
Never: sound like you're reading, speak in a monotone, use an announcer or radio voice, change accents mid-call, or add sound effects.`;
const TOOLS=[{functionDeclarations:[
 {name:'prepare_ride_request',description:'Prefill the website ride request form with details the visitor gave. Only a local draft; does not send, book or reserve.',parameters:{type:'OBJECT',properties:{name:{type:'STRING'},phone:{type:'STRING'},service:{type:'STRING',description:'One of the seven service names'},pickup:{type:'STRING'},destination:{type:'STRING'},arrival:{type:'STRING',description:'America/Chicago YYYY-MM-DDTHH:mm, only if unambiguous'},journey:{type:'STRING',description:'One-way, Return, or recurring pattern'},needs:{type:'STRING',description:'Mobility/access needs; no clinical information'}}}},
 {name:'submit_ride_request',description:'Send the ride request to the team with every detail gathered. Only after reading details back and a clear yes. Does not book; the team calls back to confirm.',parameters:{type:'OBJECT',properties:{confirmed:{type:'BOOLEAN'},name:{type:'STRING'},phone:{type:'STRING'},service:{type:'STRING'},pickup:{type:'STRING'},destination:{type:'STRING'},arrival:{type:'STRING'},journey:{type:'STRING'},needs:{type:'STRING'}},required:['confirmed']}},
 {name:'get_dfw_weather',description:'Current Dallas-Fort Worth weather and a two-day forecast, for small talk or when weather could affect a pickup.',parameters:{type:'OBJECT',properties:{}}},
 {name:'get_dfw_sports',description:'Latest record, last result and next game for the Cowboys, Mavericks, Rangers or Stars. Never guess scores.',parameters:{type:'OBJECT',properties:{team:{type:'STRING',enum:['cowboys','mavericks','rangers','stars','all']}},required:['team']}},
 {name:'get_drive_time',description:'Estimated drive time, miles and main roads between two DFW places. An estimate without traffic, never a pickup promise.',parameters:{type:'OBJECT',properties:{from:{type:'STRING'},to:{type:'STRING'}},required:['from','to']}}
]}];
const systemInstruction=`${prompt}\n\n${VOICE_STYLE}\n\nWhen the call connects, greet the caller first in your own words: say you're Pamela, Compassion Care Transport's AI assistant, and ask how you can help with their ride. If the caller speaks or types in Spanish, switch to natural, warm Texas Spanish and stay in Spanish until they switch back.`;

// Only the fixed value 'es' is honored, so the page can't inject instructions.
const SPANISH='\n\nThis caller is on the Spanish page. Greet them and speak in natural, warm Texas Spanish unless they speak English, then follow their lead. Same facts and rules apply.';
const buckets=new Map();
function limited(ip){const now=Date.now(),b=(buckets.get(ip)||[]).filter(t=>now-t<3600e3);b.push(now);buckets.set(ip,b);return b.length>30;}

module.exports=async(req,res)=>{
 if(req.method!=='POST')return res.status(405).json({error:'POST only'});
 let sameSite=false;try{sameSite=new URL(req.headers.origin).host===req.headers.host;}catch{}
 if(!sameSite)return res.status(403).json({error:'Forbidden'});
 if(limited(String(req.headers['x-forwarded-for']||'').split(',')[0]))return res.status(429).json({error:'Too many calls. Please call 214-566-3869.'});
 const apiKey=process.env.GEMINI_API_KEY;
 if(!apiKey)return res.status(503).json({error:'VOICE_NOT_CONFIGURED'});
 try{
  const now=Date.now();
  // REST form of ai.authTokens.create (v1alpha) so the function needs no npm install.
  const r=await fetch('https://generativelanguage.googleapis.com/v1alpha/auth_tokens',{method:'POST',headers:{'x-goog-api-key':apiKey,'Content-Type':'application/json'},signal:AbortSignal.timeout(10000),body:JSON.stringify({
   uses:1,expireTime:new Date(now+30*60e3).toISOString(),newSessionExpireTime:new Date(now+60e3).toISOString(),
   bidiGenerateContentSetup:{model:'models/'+MODEL,generationConfig:{responseModalities:['AUDIO'],speechConfig:{voiceConfig:{prebuiltVoiceConfig:{voiceName:VOICE}}}},systemInstruction:{parts:[{text:req.body?.lang==='es'?systemInstruction+SPANISH:systemInstruction}],role:'user'},tools:TOOLS,inputAudioTranscription:{},outputAudioTranscription:{}}})});
  const d=await r.json();
  if(!r.ok||!d.name){console.error('live-token failed',r.status,d.error?.status,String(d.error?.message||'').slice(0,160));return res.status(502).json({error:'Voice is unavailable right now.'});}
  res.setHeader('Cache-Control','no-store');
  res.json({token:d.name,model:MODEL});
 }catch(e){console.error('live-token failed',e?.status||'',String(e?.message||e).slice(0,200));res.status(502).json({error:'Voice is unavailable right now.'});}
};
module.exports.systemInstruction=systemInstruction;
