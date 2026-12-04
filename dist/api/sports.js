// DFW teams' record, last result and next game for Pamela's small talk (ESPN public scoreboard, no key).
const TEAMS={cowboys:['football/nfl','dal','Cowboys'],mavericks:['basketball/nba','dal','Mavericks'],rangers:['baseball/mlb','tex','Rangers'],stars:['hockey/nhl','dal','Stars']};
const game=(e,abbr)=>{
 const c=e.competitions[0],us=c.competitors.find(x=>x.team.abbreviation.toLowerCase()===abbr)||c.competitors[0],them=c.competitors.find(x=>x!==us);
 const score=x=>x.score?.displayValue??x.score;
 return {date:e.date.slice(0,10),opponent:them?.team.displayName,home:us.homeAway==='home',
  ...(c.status.type.completed?{result:us.winner?'won':'lost',score:`${score(us)}-${score(them)}`}:{status:c.status.type.description})};
};
async function team(key){
 const [path,abbr,name]=TEAMS[key];
 const d=await fetch(`https://site.api.espn.com/apis/site/v2/sports/${path}/teams/${abbr}/schedule`,{signal:AbortSignal.timeout(6000)}).then(r=>r.json());
 const done=d.events.filter(e=>e.competitions[0].status.type.completed),next=d.events.find(e=>!e.competitions[0].status.type.completed);
 return {team:name,record:d.team?.recordSummary||null,season:d.season?.displayName||null,last:done.length?game(done[done.length-1],abbr):null,next:next?game(next,abbr):null};
}
module.exports=async(req,res)=>{
 const ask=String(req.query?.team||'all').toLowerCase();
 const keys=ask in TEAMS?[ask]:Object.keys(TEAMS);
 const out=await Promise.all(keys.map(k=>team(k).catch(()=>({team:TEAMS[k][2],error:'unavailable'}))));
 res.setHeader('Cache-Control','public, s-maxage=600, stale-while-revalidate=1800');
 res.json({teams:out,note:'Mention casually; scores are from ESPN.'});
};
module.exports.game=game;
