// The same frozen directional field as the listening board. Only the sensor
// coordinates adapt. A pulse adds strain at one contact in the voice lattice.
import Tap from '../docs/bolt/tapear.js';
import weights from '../docs/bolt/tapear-weights.js';
import {develop as atlas} from './partner_atlas.mjs';

const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const vector=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);
const fresh=()=>({quiet:[],center:null,unit:null,time:null,drive:null,pulse:null,
  above:false,h:null,C:Array.from({length:3},()=>[0,0,0]),count:0});

function dominant(C,threshold){
  const diag=C.map((r,i)=>r[i]), trace=diag.reduce((a,b)=>a+b);
  if(!trace)return null;
  let a=C[diag.indexOf(Math.max(...diag))];
  for(let i=0;i<10;i++){
    const b=C.map(r=>dot(r,a)), n=Math.hypot(...b);
    if(!n)return null;
    a=b.map(x=>x/n);
  }
  return dot(a,C.map(r=>dot(r,a)))>=threshold*trace?a:null;
}

export function ear(g,saved){
  let s=saved===undefined?fresh():structuredClone(saved), step;
  const W=weights.hard, dirs=Tap.sphere(g.points,g.seed);
  if(!s||!Array.isArray(s.C)||s.C.length!==3||!s.C.every(r=>vector(r,3))||
     !Number.isSafeInteger(s.count)||s.count<0||typeof s.above!=='boolean'||
     ![s.time,s.drive,s.pulse].every(t=>t===null||Number.isFinite(t))||
     !Array.isArray(s.quiet)||s.quiet.length>256||!s.quiet.every(r=>vector([r.t,r.x,r.y,r.z],4))||
     !(s.h===null?s.center===null&&s.unit===null:
       Array.isArray(s.h)&&s.h.length===g.points&&s.h.every(v=>vector(v,W.H))&&
       vector(s.center,3)&&Number.isFinite(s.unit)&&s.unit>0&&s.time!==null))
    throw Error('Invalid thump checkpoint');
  function start(){
    step=Tap.stream(W,dirs);
    // The frozen field exposes its newly installed state to observe(). Restore
    // those cells in place before the first real sample, discarding the readout.
    if(s.h)step([0,0,0],.1,h=>h.forEach((v,i)=>v.set(s.h[i])));
  }
  start();
  const observe=h=>{s.h=h.map(v=>Array.from(v));};
  const empty={ready:false,hit:false,score:0,projected:false};
  function sense(t,v,roll,cut={}){
    if(!vector(v,3)||cut.sensor==='accelerometer'||cut.disconnected||
       (s.time!==null&&(t<=s.time||t-s.time>.4))){
      s=fresh();start();
      if(!vector(v,3)||cut.sensor==='accelerometer'||cut.disconnected)return empty;
    }
    const dt=t-s.time;
    s.time=t;
    if(vector(roll,2)&&Math.hypot(...roll)>0&&cut.sensor!=='applied_roll')s.drive=t;
    if(!s.center){
      if(!s.quiet.length||t-s.quiet[0].t<1||s.quiet.length<2){
        if(s.quiet.length<256)s.quiet.push({t,x:v[0],y:v[1],z:v[2]});
        return empty;
      }
      const q=Tap.ownUnits(s.quiet), r=s.quiet[0];
      s.center=[r.x,r.y,r.z].map((x,i)=>x-q.x[0][i]*q.unit);
      s.unit=q.unit;
      q.x.forEach((x,i)=>{s.above=step(x,q.dt[i],observe)>.5;});
      s.quiet=[];
    }
    let x=v.map((a,i)=>(a-s.center[i])/s.unit);
    const active=s.drive!==null&&t-s.drive<g.tail;
    // Use only earlier samples to estimate the nuisance direction.
    const axis=active&&!cut.rawEar&&s.count>=g.support&&dominant(s.C,g.dominance);
    if(active&&!cut.freeze&&!cut.lock){
      // Bound the influence of a knock across a well-established axis.
      // Keep a nonzero update so a lasting change can teach a new axis.
      const residual=axis?Math.hypot(...x.map((a,i)=>a-dot(axis,x)*axis[i])):0;
      const weight=1/(1+(residual/g.width)**2);
      s.C.forEach((r,i)=>r.forEach((a,j)=>r[j]=g.retention*a+weight*x[i]*x[j]));
      s.count++;
    }
    if(axis){
      const k=dot(axis,x);
      x=x.map((a,i)=>a-k*axis[i]);
    }
    const score=step(x,dt,observe);
    const hit=score>.5&&!s.above&&(s.pulse===null||t-s.pulse>=Tap.REFRACTORY);
    s.above=score>.5;
    if(hit)s.pulse=t;
    return {ready:true,hit,score,projected:!!axis};
  }
  return {sense,save:()=>structuredClone(s)};
}

export function develop(board,saved){
  const {thump,...base}=saved??{},g=board.thump;
  const field=ear(g,base.time==null?undefined:thump);
  let core=atlas(board,saved?base:undefined);
  return {
    save:()=>({...core.save(),thump:field.save()}),
    sense(packet,cut={}){
      const p=packet.ports;
      const heard=field.sense(packet.t,p?.accelerometer,p?.applied_roll,cut);
      if(heard.hit&&!cut.muteThump){
        const state=core.save();
        state.voice.v[g.site]+=g.coupling;
        core=atlas(board,state);
      }
      return {...core.sense(packet,cut),thump:heard};
    }
  };
}
