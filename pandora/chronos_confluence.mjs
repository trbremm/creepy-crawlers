// The examiner owns the channel geometry. Only ordinary body packets
// cross the boundary into the volume. There is no direction teacher.
import {readFileSync} from 'node:fs';
import {create} from '../volumes/bolt-value.mjs';
import assert from 'node:assert/strict';
const {board,experience}=JSON.parse(readFileSync(0,'utf8'));
const make=(saved,cut={})=>create(board,experience,saved,cut);
const birth=make().save();
function packet(t,x=0,z=0){
  return {t,velocity:[0,0],position:[0,0],accelerometer:{x,y:0,z:1},
    attitude:{pitch:0,roll:0,yaw:0},gyroscope:{x:0,y:0,z}};
}
const pairs=[[-1,-1],[-1,1],[1,-1],[1,1]];
const clone=x=>JSON.parse(JSON.stringify(x));
function rng(seed){
  let x=seed;
  return ()=>((x=(Math.imul(x,1664525)+1013904223)>>>0)/4294967296);
}
// Independent bouts retain only the addressed synapses. In the continuous
// comparison even the fast state persists and the original clock advances.
function bout(cells,world,[a,b],amplitude,cut={},lag=4,echo=false){
  const start=clone(birth);
  start.ears.cells=clone(cells);
  const c=make(start,cut);
  const free=world*a*b;
  let speed=0,y=0,first=null,tick=-1,leaf;
  for(let i=0;i<18;i++){
    const cue=i===6-lag?amplitude:echo&&i===8-lag?-amplitude*Math.exp(-.2/board.ears.tau):0;
    const s=packet(i/10,a*cue,b*360*cue);
    s.velocity=[0,speed];s.position=[0,y];
    const r=c.step(s);
    if(r.mind.action==='ask'&&first===null){
      first=Math.sign(r.heading);tick=i;leaf=r.mind.chorus.leaf;
    }
    if(r.mind.action==='observed')break;
    // A one-sided slot admits motion in only one direction. The other
    // side and the front are blocked. No slot label goes to the reader.
    const intended=r.speed*Math.sin(r.heading);
    speed+=.65*((intended*free>0?intended:0)-speed);
    y+=.1*speed;
  }
  assert.equal(tick,6);
  return {first,leaf,pass:free*y>.1,distance:free*y,cells:c.save().ears.cells};
}
// No sensory resets in this transfer. A sustained lateral load and spin
// describe a new slot every 79 ticks. Add the acceleration of the body.
function continuous(cells,world,cut={}){
  const start=clone(birth);
  start.ears.cells=clone(cells);
  const c=make(start,cut);
  let speed=0,y=0,previous=0,path=0,asks=0,correct=0;
  for(let i=0;i<316;i++){
    const [a,b]=pairs[Math.floor(i/79)],free=a*b*world;
    const s=packet(i/10,a*.26+(speed-previous)/.980665,b*84);
    s.velocity=[0,speed];s.position=[0,y];
    const r=c.step(s);
    if(r.mind.action==='ask'){
      asks++;
      correct+=Number(Math.sign(r.heading)===free);
    }
    const intended=r.speed*Math.sin(r.heading);
    previous=speed;
    speed+=.65*((intended*free>0?intended:0)-speed);
    y+=.1*speed;path+=.1*Math.abs(speed);
  }
  return {asks,correct,path:+path.toFixed(3)};
}
const streams=[];
const totals={},examples=[];
function score(name,row){
  const a=totals[name]??={passed:0,n:0,travel:0};
  a.passed+=Number(row.pass);a.n++;a.travel+=row.distance;
}
for(const seed of [71,72,73]){
  const random=rng(seed+500);
  const trained=[];
  for(const world of [-1,1]){
    const practice=rng(seed);
    let cells=birth.ears.cells;
    for(let epoch=0;epoch<4;epoch++){
      const order=pairs.slice();
      for(let i=3;i>0;i--){
        const j=Math.floor(practice()*(i+1));[order[i],order[j]]=[order[j],order[i]];
      }
      for(const pair of order){
        const row=bout(cells,world,pair,.5+.18*practice());
        if(seed===71&&pair===pairs[0])examples.push([world,epoch,row.leaf,row.first,row.pass]);
        score('practice'+epoch,row);
        cells=row.cells;
      }
    }
    trained.push(cells);
    if(seed===71)streams.push({world,intact:continuous(cells,world),
      direct:continuous(cells,world,{direct:true}),cold:continuous(birth.ears.cells,world)});
  }
  for(const [i,world] of [-1,1].entries())for(const pair of pairs){
    for(const amp of [.24+.10*random(),.77+.13*random()]){
      for(const [name,cut] of Object.entries({intact:{},flat:{flat:true},mute:{mute:true},
          accelCut:{accel:true},gyroCut:{gyro:true},direct:{direct:true},noLag:{noLag:true},
          noHistory:{noHistory:true},noRead:{read:true},swap:{swap:true},noGland:{off:true}}))
        score(name,bout(trained[i],world,pair,amp,cut));
      score('transplant',bout(trained[1-i],world,pair,amp));
      score('newTiming',bout(trained[i],world,pair,amp,{},3));
      score('longerDelay',bout(trained[i],world,pair,amp,{},5));
      for(const [name,cut] of Object.entries({echo:{},echoDirect:{direct:true},echoTape:{tape:true},
          echoNoLag:{noLag:true},echoNoHistory:{noHistory:true}}))
        score(name,bout(trained[i],world,pair,amp,cut,4,true));
      for(const d of [3,5]){
        score('echoLag'+d,bout(trained[i],world,pair,amp,{},d,true));
        score('tapeLag'+d,bout(trained[i],world,pair,amp,{tape:true,single:true},d,true));
        score('singleLag'+d,bout(trained[i],world,pair,amp,{single:true},d,true));
        score('slowDirectLag'+d,bout(trained[i],world,pair,amp,{direct:true},d,true));
      }
      score('singleEcho',bout(trained[i],world,pair,amp,{single:true},4,true));
      score('singleDirectEcho',bout(trained[i],world,pair,amp,{single:true,direct:true},4,true));
      score('singleNoLagEcho',bout(trained[i],world,pair,amp,{single:true,noLag:true},4,true));
    }
  }
}
for(const a of Object.values(totals))a.travel=+(a.travel/a.n).toFixed(4);
console.log(JSON.stringify({totals,examples,streams}));
