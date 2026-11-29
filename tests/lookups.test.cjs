const test=require('node:test');const assert=require('node:assert/strict');
const {game}=require('../dist/api/sports.js');const {mainRoads}=require('../dist/api/drive-time.js');
test('sports game summary reads result from the team side',()=>{
 const e={date:'2026-11-26T21:30Z',competitions:[{status:{type:{completed:true}},competitors:[
  {team:{abbreviation:'DAL',displayName:'Dallas Cowboys'},homeAway:'home',winner:false,score:{displayValue:'38'}},
  {team:{abbreviation:'PHI',displayName:'Philadelphia Eagles'},homeAway:'away',winner:true,score:{displayValue:'39'}}]}]};
 assert.deepEqual(game(e,'dal'),{date:'2026-11-26',opponent:'Philadelphia Eagles',home:true,result:'lost',score:'38-39'});
});
test('main roads ranks by distance driven',()=>{
 assert.deepEqual(mainRoads([{steps:[{ref:'I 30',distance:9000},{name:'Main St',distance:500},{ref:'I 635',distance:12000},{name:'',distance:50}]}]),['I 635','I 30','Main St']);
});
