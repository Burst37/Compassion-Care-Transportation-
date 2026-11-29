// Approximate drive time and main roads between two DFW places (OpenStreetMap Nominatim + OSRM, no key).
const UA='CompassionCareTransport/1.0 (+https://compassion-care-transport.vercel.app)';
async function place(q){
 // Bias to the DFW metro box; fall back to Texas.
 const u='https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=us&viewbox=-97.95,33.45,-96.0,32.2&q='+encodeURIComponent(/\b(tx|texas)\b/i.test(q)?q:q+', Texas');
 const [p]=await fetch(u,{headers:{'User-Agent':UA},signal:AbortSignal.timeout(6000)}).then(r=>r.json());
 if(!p)throw new Error('not_found:'+q);
 return {lat:+p.lat,lon:+p.lon,name:p.display_name.split(',').slice(0,3).join(',')};
}
function mainRoads(legs){
 const by={};
 for(const s of legs.flatMap(l=>l.steps))if(s.name||s.ref){const k=s.ref||s.name;by[k]=(by[k]||0)+s.distance;}
 return Object.entries(by).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([k])=>k);
}
module.exports=async(req,res)=>{
 const from=String(req.query?.from||'').slice(0,200),to=String(req.query?.to||'').slice(0,200);
 if(!from.trim()||!to.trim())return res.status(400).json({error:'Need both from and to.'});
 try{
  const [a,b]=await Promise.all([place(from),place(to)]);
  const r=await fetch(`https://router.project-osrm.org/route/v1/driving/${a.lon},${a.lat};${b.lon},${b.lat}?overview=false&steps=true`,{signal:AbortSignal.timeout(6000)}).then(r=>r.json());
  const route=r.routes?.[0];if(!route)throw new Error('no_route');
  res.setHeader('Cache-Control','public, s-maxage=3600');
  res.json({from:a.name,to:b.name,minutes:Math.round(route.duration/60),miles:Math.round(route.distance/1609.34),main_roads:mainRoads(route.legs),
   note:'Estimate without traffic. Rush hour can add time. Pickup time is confirmed by the team.'});
 }catch(e){
  const missing=String(e.message).startsWith('not_found:');
  res.status(missing?404:502).json({error:missing?'Could not find '+e.message.slice(10)+'. Ask for a fuller address or city.':'Directions are unavailable right now.'});
 }
};
module.exports.mainRoads=mainRoads;
