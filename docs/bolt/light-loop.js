import {recognize} from './light-place.js';
import {evidence,trust} from './light-trust.js';
import {controllers} from './light-trust-weights.js';
import {makeMood} from './light-mood.js';
import {makePolicy} from './mood-policy.js';

const tau=2*Math.PI;
const wrap=x=>Math.atan2(Math.sin(x),Math.cos(x));
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const add=(p,v)=>[p[0]+v[0],p[1]+v[1]];
const move=(p,s,a)=>add(p,[s*Math.cos(a),s*Math.sin(a)]);

function random(seed){
  let s=seed;
  const u=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)+.5)/2**32;
  return ()=>Math.sqrt(-2*Math.log(u()))*Math.cos(tau*u());
}

// Prescribed paths. Only this fixture and the scorer see the room.
export function apartment({seed=11,scene='steady',drift=12}={}){
  const noise=random(seed*7919),phase=noise()*2;
  const lamps=[[1.15,.85,380],[3.95,1.55,240],[2.25,3.35,300]]
    .map(([x,y,p])=>[x+.12*noise(),y+.12*noise(),p*(1+.07*noise())]);
  const scale=1+.055+.01*noise(),sign=seed%2?1:-1;
  const extraLamp=[3.5,.65,210];
  const path=[];
  const point=(a,d)=>[2.5+(1.77+d)*Math.cos(a)+.21*Math.sin(2*a+phase),
    2+(1.32+d)*Math.sin(a)+.17*Math.sin(3*a+phase)];
  const start=point(0,0);
  let prev=start,travel=0;
  for(let i=0;i<=300;i++){
    const pass=i<=100?0:i<=200?1:2;
    const base=tau*i/100;
    const a=base+(scene==='pace'&&pass>0 ? .16*Math.sin(2*base) : 0);
    const offset=pass===0 ? 0 : (scene==='detour' ? .43 : .055)*Math.sin(2*a)*Math.cos(phase+pass);
    const pos=point(a,offset),stride=dist(pos,prev);
    travel+=stride;
    const off=scene==='outage'&&pass===1;
    // The compressed day is a fixture. Only the resulting lux enters memory.
    const middle=pass===1;
    const dark=middle&&(scene==='dark'||scene==='window');
    const extra=(middle&&scene==='extra')||(pass>0&&scene==='permanent');
    const sun=middle&&scene==='day'&&i<200?Math.sin(Math.PI*(i-100)/100)**2:
      middle&&scene==='window'?1:0;
    const cloud=scene==='cloud'&&middle ? (i>=131&&i<161 ? .12 : 1) : 0;
    const daylight=scene==='diffuse'&&middle?100:(sun+cloud)*(80+420*Math.exp(-pos[0]/2));
    const sources=extra?[...lamps,extraLamp]:lamps;
    const lux=scene==='uniform'?310:dark?2+daylight:sources.reduce((s,[x,y,p],j)=>{
      if(off&&j===0)return s;
      const r2=(pos[0]-x)**2+(pos[1]-y)**2;
      return s+p/(1+r2/2.15**2)**1.5;
    },45+daylight);
    const angle=Math.atan2(pos[1]-prev[1],pos[0]-prev[0]);
    const reading={step:stride*(scale+.02*noise()),
      yaw:angle+sign*travel*drift*Math.PI/1800+.022*noise(),lux:Math.max(0,lux+3*noise())};
    path.push({pos,pass,off,reading,dark,extra,sun:sun+cloud,daylight});
    prev=pos;
  }
  return {lamps,extraLamp,path,start};
}

// Historical controls only. They never run on the learned path.
function referenceMatcher(mode){
  let streak=0,previous=-1;
  return (survey,recent)=>{
    const n=recent.length;
    let best=Infinity,index=-1;
    const losses=[];
    for(let i=n-1;i<survey.length;i++){
      let loss=0;
      for(let j=0;j<n;j++)loss+=(survey[i-j]-recent[n-1-j])**2;
      const score=Math.sqrt(loss/n);
      losses[i]=score;
      if(score<best){best=score;index=i;}
    }
    const rival=losses.reduce((v,e,i)=>Math.abs(i-index)>5?Math.min(e,v):v,Infinity);
    const accepted=best<10&&(mode==='single'||rival-best>4);
    streak=accepted?(Math.abs(index-previous-1)<=1?streak+1:1):0;
    previous=index;
    return (mode==='single'?accepted:streak>=3)?index:-1;
  };
}

function handMotion(){
  let cooldown=0;
  return (distance,turn)=>{
    cooldown--;
    if(distance===undefined)return;
    const use=cooldown<=0&&distance<1.2&&Math.abs(turn)<.7;
    if(use)cooldown=8;
    return {use,position:.65,heading:.4};
  };
}

export function localizer(mode='trust',model,controller=controllers[0],start=0){
  const map=[],surveyLux=[],recent=[],walk=[];
  const n=mode==='single'||mode==='strict'?1:12;
  const mood=['pascal','recent','equal','zeta','harmonic'].includes(mode)?makePolicy(start,mode):
    ['mood','instant','relative','pilot','reactive'].includes(mode)?makeMood(mode,start):null;
  const choose=mood||mode==='learned'||mode==='trust'?(s,q)=>recognize(s,q,model):referenceMatcher(mode);
  const hand=mood||mode==='trust'?null:handMotion();
  let pos=[0,0],bias=0;
  return function observe({step,yaw,lux},survey){
    pos=move(pos,step,yaw+bias);
    if(survey){
      map.push({pos,yaw,step,lux});
      surveyLux.push(lux);
      return {pos,bias};
    }
    recent.push(lux);
    walk.push({step,yaw,lux});
    if(walk.length>n)walk.shift();
    if(recent.length>n)recent.shift();
    if(mode==='dead'||recent.length<n)return {pos,bias};
    const raw=()=>choose(surveyLux,recent);
    const feeling=mood?.(map,walk,raw);
    const index=feeling?feeling.index:raw();
    let match,decision;
    if(index>=0){
      const candidate=map[index];
      const correction=wrap(candidate.yaw-yaw-bias);
      const gap=dist(pos,candidate.pos);
      decision=hand?hand(gap,correction):
        trust(evidence(map.slice(index-n+1,index+1),feeling?.adjusted??walk,gap,correction),controller);
      if(decision.use){
        pos=add(pos,candidate.pos.map((v,k)=>(v-pos[k])*decision.position));
        bias+=decision.heading*correction;
        match=index;
      }
    }else if(hand)hand();
    return {pos,bias,match,index,decision,feeling};
  };
}

export function replay(options,mode='trust',model,controller,start=0){
  const room=apartment(options),estimate=localizer(mode,model,controller,start),dead=localizer('dead');
  for(const frame of room.path){
    const scan=frame.pass===0;
    const r=estimate(frame.reading,scan);
    frame.raw=add(room.start,dead(frame.reading,scan).pos);
    frame.fixed=add(room.start,r.pos);
    frame.error=dist(frame.fixed,frame.pos);
    frame.before=dist(frame.raw,frame.pos);
    frame.nomination=r.index;
    frame.decision=r.decision;
    frame.feeling=r.feeling;
    frame.bias=r.bias;
    frame.match=r.match;
    if(r.match!==undefined)frame.alias=dist(frame.pos,room.path[r.match].pos)>.4;
  }
  return room;
}
