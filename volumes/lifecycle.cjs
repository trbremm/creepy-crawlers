/* A lifetime of the #86 swimmer, with a maintenance decision between tides.
   node volumes/lifecycle.cjs fit NEW.json
   node volumes/check_lifecycle.cjs NEW.json */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {random}=require('./genome_foragers.cjs');
const {cell,bud}=require('./genome_buds.cjs');
const memory=require('./results/development_memory.json');
const anatomy=require('./results/development_freeze.json');
assert.equal(anatomy.memory,memory.plan);

// BEGIN lifetime
const actions=['wait','repair','extend','replace'];
const prices={wait:0,repair:.10,extend:.22,replace:.85};
const seasons=24;

function schedules(seed,n) {
  const r=random(seed), lives=[];
  for(let i=0;i<n;i++){
    const tides=Array.from({length:seasons},()=>({
      x:8.6+2.6*r(),y:1.55+1.6*r(),top:r()<.5?1:-1,
      shock:r()<.18?.55+.4*r():0
    }));
    for(const flavor of [-1,1])lives.push({flavor,tides});
  }
  return lives;
}

function body(g){
  // The added pairs face the same sampling sites. Their contributions average.
  const recipe={...g,heading:Math.PI/2,sweep:Math.PI,fork:0,shift:Math.PI/2,hunger:0,affinity:0};
  const cells=[cell(recipe,0,-1,0,0,recipe.heading,0,2)];
  for(let id=1;id<=2;id++)if(!bud(recipe,cells[0],cells,id))throw Error('No sensor pair');
  if(cells[0].incoming.length!==2)throw Error('Expected both feelers');
  return {gain:g.gain,reach:cells[1].y,upper:cells[1].send,lower:cells[2].send};
}

function begin(flavor){
  // A single write at birth. Subsequent replacements see only the stored code.
  const old=memory.steps[0][memory.start[0]][flavor===1?3:2][0];
  return {age:0,damage:0,pairs:[0],layout:1,bit:memory.transfer[old],reserve:0,y:0};
}
function sensitivity(s){
  let total=0;
  for(const a of s.pairs)total+=Math.pow(.76,a);
  return total/s.pairs.length*(1-s.damage)/(1+(s.age/13)**2);
}
function choose(g,s){
  const loss=1-sensitivity(s);
  const sensors=g.gainOnly?[1,loss]:[1,loss,s.damage,s.age/12,(s.pairs.length-1)/2];
  let best=0,action='wait';
  for(let i=0;i<3;i++){
    const weights=g.weights[i];
    let score=0;
    for(let j=0;j<sensors.length;j++)score+=weights[j]*sensors[j];
    if(score>best){best=score;action=actions[i+1];}
  }
  return action;
}
function maintain(s,action,copy){
  if(action==='repair')s.damage=0;
  if(action==='extend')s.pairs.push(0);
  if(action==='replace'){
    const next=1-s.layout;
    // Both maps are one-to-one in the verified two-state taste contract.
    const transferred=next ? memory.transfer[s.bit] :
      Number(Object.keys(memory.transfer).find(k=>memory.transfer[k]===s.bit));
    s.bit=copy?transferred:memory.start[next];
    s.layout=next;s.damage=0;s.age=0;s.pairs=[0];
  }
}
function passage(b,w,taste,gain,track){
  // New patch relative to the swimmer's current position. Only odor drives steering.
  const reach=b.reach,amp=b.gain*gain*taste/2;
  let y=0,ate=0;
  for(let tick=0;tick<40;tick++){
    const x=tick*.32,dx2=(x-w.x)**2;
    const upper=y+reach,lower=y-reach;
    const smell=z=>w.top*(Math.exp(-(dx2+(z-w.y)**2)/8)-Math.exp(-(dx2+(z+w.y)**2)/8));
    const odor=[smell(upper),smell(lower)];
    // A track owns one passage. Previews never write into the next swimmer.
    const bend=track && globalThis.HyperBench?.bank(track,odor);
    const signal=b.upper*Math.tanh(odor[0]+(bend?.[0]??0))+b.lower*Math.tanh(odor[1]+(bend?.[1]??0));
    if(track)track.push([x,y]);
    if(dx2+(y-(taste===w.top?w.y:-w.y))**2<=.62**2){ate=taste;break;}
    y+=.38*Math.tanh(amp*signal);
  }
  return {ate,y};
}
function tide(s,b,g,w,flavor,opts={},forced=null,track=null){
  const shock=opts.noDamage?0:w.shock;
  s.damage=1-(1-s.damage)*(1-shock);
  const age=s.age,damage=s.damage,before=sensitivity(s);
  let action=forced??choose(g,s);
  if(opts.block===action)action='wait';
  maintain(s,action,g.copy&&!opts.cold);
  const upkeep=opts.free?0:.02+.008*s.age+.025*s.pairs.length;
  const cost=upkeep+prices[action]*(opts.price??1);
  const taste=memory.steps[s.layout][s.bit][0][1],gain=sensitivity(s);
  const trip=passage(b,w,taste,gain,track);
  const meal=Number(trip.ate===flavor);
  s.reserve+=meal-cost;s.y+=trip.y;
  if(!opts.noAge){
    s.age++;
    for(let i=0;i<s.pairs.length;i++)s.pairs[i]++;
  }
  return {age,damage,shock,before,action,upkeep,cost,gain,taste,meal,ate:trip.ate,
    pairs:s.pairs.length,net:s.reserve,layout:s.layout,bit:s.bit};
}
function life(b,g,world,opts={},log=null){
  const s=begin(world.flavor);
  for(let i=0;i<world.tides.length;i++){
    const row=tide(s,b,g,world.tides[i],world.flavor,opts,opts.schedule?.[i]);
    if(log)log.push(row);
  }
  return s.reserve;
}
// END lifetime

function founder(r,gainOnly){
  return {gainOnly,copy:r()<.5,weights:Array.from({length:3},()=>
    Array.from({length:gainOnly?2:5},(_,i)=>i?4*r()-2:-r()))};
}
function mutate(r,g){
  const weights=g.weights.map(w=>w.map(v=>r()<.20?v+(r()-r())*1.6:v));
  return {...g,copy:r()<.08?!g.copy:g.copy,weights};
}
function mean(values){return values.reduce((a,b)=>a+b,0)/values.length;}
function score(b,g,worlds,opts){return mean(worlds.map(w=>life(b,g,w,opts)));}
function select(b,seed,gainOnly){
  const r=random(seed),curve=[];
  let pop=Array.from({length:28},()=>founder(r,gainOnly));
  for(let generation=0;generation<22;generation++){
    const worlds=schedules(9100000+seed*100+generation,5);
    const ranked=pop.map(g=>({g,net:score(b,g,worlds),draw:r()}))
      .sort((a,b)=>b.net-a.net||a.draw-b.draw);
    curve.push([ranked[0].net,mean(ranked.map(p=>p.net))]);
    pop=Array.from({length:28},(_,i)=>i<5?ranked[i].g:mutate(r,ranked[Math.floor(7*r())].g));
  }
  const validation=schedules(912000+seed,16);
  const finalists=pop.slice(0,5).map(g=>({g,net:score(b,g,validation)})).sort((a,b)=>b.net-a.net);
  return {...finalists[0],curve};
}
function timer(period){
  return Array.from({length:seasons},(_,i)=>i&&i%period===0?'replace':'wait');
}
function fit(){
  const lines=anatomy.lines.map(({selected})=>{
    const seed=selected.seed,b=body(selected.genome);
    const full=select(b,seed,false),gain=select(b,seed,true);
    const validation=schedules(912000+seed,16);
    const intervals=Array.from({length:seasons},(_,i)=>({period:i+1,
      net:score(b,{copy:true},validation,{schedule:timer(i+1)})})).sort((a,b)=>b.net-a.net);
    console.log(seed,'validation',full.net,gain.net,intervals[0]);
    return {seed,b,full,gain,intervals};
  });
  return {memory:memory.plan,prices,lines};
}
if(require.main===module){
  const [action,file]=process.argv.slice(2);
  assert.equal(action,'fit');
  fs.writeFileSync(file,JSON.stringify(fit(),null,2)+'\n',{flag:'wx'});
}
module.exports={begin,body,life,choose,tide,maintain,sensitivity,actions,schedules,prices,timer,mean};
