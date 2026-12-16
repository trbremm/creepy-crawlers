'use strict';
// Two quiet listening windows separated by a simulated motor action.
// Geometry is in the sensor frame. The plant starts facing along +y.
const {execFileSync}=require('node:child_process');
const path=require('node:path');
const assert=require('node:assert/strict');
const paths=JSON.parse(execFileSync('python',[path.join(__dirname,'rocking.py'),'paths']));
const {recording}=require('./directional-taps.cjs');
const {attentionReflex}=require('./attention-reflex.cjs');
const ear=require('../docs/bolt/tapear.js');
const weights=require('../docs/bolt/tapear-weights.js').mix;

function listen(rows,ambiguous) {
  const {x,dt,quietCount}=ear.ownUnits(rows);
  const p=ear.hear(weights,x,dt,ear.sphere(16,716));
  const reflex=attentionReflex();
  for(let i=quietCount;i<rows.length;i++){
    const event=reflex(rows[i].t,p[i],x[i][0],x[i][1],ambiguous);
    if(!event) continue;
    // Principal undirected line of horizontal vibration about quiet baseline.
    let xx=0, xy=0, yy=0;
    for(let j=i-1;j>=quietCount && rows[j].t>=event.onset;j--){
      const [a,b]=x[j]; xx+=a*a; xy+=a*b; yy+=b*b;
    }
    const axis=event.weak ? null : .5*Math.atan2(2*xy,xx-yy);
    return {request:event.request,axis,onset:event.onset};
  }
  return {request:false,axis:null};
}

function resolve(first,second,dy) {
  if(first==null || second==null || Math.abs(dy)<.001) return 0;
  const cross=Math.sin(second-first);
  if(Math.abs(cross)<Math.sin(Math.PI/15)) return 0;
  // Intersection of two lines through (0,0) and (0,dy). Only its x sign is read.
  return Math.sign(-dy*Math.cos(second)*Math.cos(first)/cross);
}
function act(action,grip,request){
  const trajectory=paths[grip][request ? action : 'wait'];
  return trajectory.at(-1)[1];
}
function sense(source,y,interval,seed,flip) {
  const angle=Math.atan2(source[1]-y,source[0]);
  const {rows}=recording('horizontal',interval,seed,angle*4/Math.PI+(flip?4:0));
  return listen(rows,true); // surface calibration says both polarities are possible
}
assert.equal(act('move','0.45',false),0);
assert.equal(resolve(.2,null,.1),0);
assert.equal(resolve(0,-.5,.1),1);
assert.equal(resolve(0,.5,.1),-1);
const trials=[];
for(const interval of [.02,.1]) for(const base of [251000,261000,271000]){
  for(let i=0;i<24;i++){
    const seed=base+i, rng=ear.rng(seed+772);
    const range=rng.uniform(.25,.55), a=rng.uniform(-.25,.25), side=i%2?1:-1;
    const source=[side*range*Math.cos(a),side*range*Math.sin(a)];
    const first=sense(source,0,interval,seed,rng.uniform()<.5);
    const flip=rng.uniform()<.5;
    const grip=i%4<2?'0.45':'0.025';
    const row={interval,seed,grip,source,first};
    for(const action of ['wait','rock','move']){
      const y=act(action,grip,first.request);
      const second=sense(source,y,interval,seed+1000,flip);
      const guess=resolve(first.axis,second.axis,y);
      row[action]={y,second,guess,outcome:!guess?'unresolved':guess===side?'right':'wrong'};
    }
    trials.push(row);
  }
  console.error('finished',interval,base);
}
console.log(JSON.stringify({paths,trials},null,2));

