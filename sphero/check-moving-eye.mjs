import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import {experiment,contrast} from '../docs/bolt/moving-eye.js';
import assert from 'node:assert/strict';
function run(angle,seed,mode,magnet=false,heading=-Math.PI/2,radius=.6,offset=0){
  const lamp=[1+radius*Math.cos(angle),.75+radius*Math.sin(angle)];
  const game=experiment(twin,sensors,{lamp,seed,mode,magnet,heading,offset});
  while(!game.done&&game.time<250)game.step();
  assert(game.done);
  const a=game.pilot.scans[0]?.bearing;
  const error=a==null?180:Math.acos(Math.cos(a-angle))*180/Math.PI;
  return {error,miss:game.miss,time:game.time,drive:game.energy.driveJoules,pos:game.ball.pos,
    reached:game.miss<=.15,wall:game.ball.hitWall,stage:game.pilot.stage,missing:a==null};
}
assert.equal(contrast(300,300,'eye'),0);
assert(contrast(500,200,'eye')>0);
assert.equal(contrast(500,200,'eye'),-contrast(200,500,'eye'));
const fresh=process.argv.includes('--fresh');
for(const mode of ['eye','still','scramble','direct','magnet']){
  if(fresh){
    const rows=[];
    for(const [j,seed] of [109,701,2099].entries())for(let i=0;i<16;i++){
      const r=run((i+.37)*Math.PI/8,seed+37*i,mode==='magnet'?'eye':mode,
        mode==='magnet',[-.8,1.05,2.4][j],[.42,.51,.6][(i+j)%3]);
      if(mode==='eye'){
        const shifted=run((i+.37)*Math.PI/8,seed+37*i,mode,false,
          [-.8,1.05,2.4][j],[.42,.51,.6][(i+j)%3],90);
        assert(Math.hypot(...shifted.pos.map((v,k)=>v-r.pos[k]))<1e-6);
        assert.equal(shifted.time,r.time);
      }
      if(process.argv.includes('--raw'))console.log(JSON.stringify({mode,i,seed,...r}));
      rows.push(r);
    }
    const median=k=>{
      const xs=rows.map(r=>r[k]).sort((a,b)=>a-b);
      return +((xs[23]+xs[24])/2).toFixed(3);
    };
    console.log(mode,{near:rows.filter(r=>r.reached).length,missing:rows.filter(r=>r.missing).length,
      within30:rows.filter(r=>r.error<=30).length,wall:rows.filter(r=>r.wall).length,
      error:median('error'),distance:median('miss'),seconds:median('time'),drive:median('drive')});
    if(mode==='eye')assert(rows.every(r=>r.reached&&r.error<30));
    continue;
  }
  const rows=Array.from({length:12},(_,i)=>run(i*Math.PI/6,11+i,mode==='magnet'?'eye':mode,mode==='magnet'));
  console.log(mode,rows.map(r=>Math.round(r.error)+'/'+Math.round(r.miss*100)).join(' '),rows.filter(r=>r.reached).length);
}
