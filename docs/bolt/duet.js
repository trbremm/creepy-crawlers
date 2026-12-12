import { MotorEnergy } from './recall/motor-energy.js';

const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const clip=(x,r)=>Math.max(-r,Math.min(r,x));
const close=.59;
const interval=200; // 4 s from the start of one double knock to the next

export function starts(seed){
  let s=seed;
  const draw=()=>((s=(1664525*s+1013904223)>>>0)+.5)/2**32;
  return [[.22+.33*draw(),.22+1.06*draw(),draw()*Math.PI*2],
          [1.45+.33*draw(),.22+1.06*draw(),draw()*Math.PI*2]];
}

// This controller receives its own pose and a scalar vibration trace.
// The other body and the evaluator are deliberately outside the closure.
function player(twin,taps,pose,protocol){
  const ball=new twin.RollingBall(), energy=new MotorEnergy();
  ball.pos=pose.slice(0,2);
  ball.th=pose[2];
  let heading=ball.th, previous, destination, stopAt=0, waiting=false;
  let outgoing=[], samples=[], lastPulse=-100, finishAfter=false;
  const p={ball,energy,moves:0,heard:0,strength:0,note:'Listening',done:false,trail:[ball.pos]};
  function call(t,stop=false){
    outgoing=stop?[t,t+40]:[t,t+15];
    if(!stop && protocol==='hold')outgoing.push(t+interval,t+interval+15);
    finishAfter=stop;
    p.note=stop?'Sending a long pair':'Calling';
  }
  function probe(t,strength){
    const step=Math.min(.21,.5*(1/strength-1)/4);
    let goal;
    for(let i=0;i<5;i++){
      goal=[ball.pos[0]+step*Math.cos(heading),ball.pos[1]+step*Math.sin(heading)];
      if(goal[0]>.065&&goal[0]<1.935&&goal[1]>.065&&goal[1]<1.435)break;
      heading+=2*Math.PI/3;
    }
    destination=goal;
    p.moves++;
    p.note='Trying a step';
    stopAt=t+165;
  }
  function hear(t,command,strength){
    p.heard++;
    p.strength=strength;
    if(command==='stop'){
      p.done=true; p.note='Heard a long pair'; outgoing=[]; destination=null;
      return;
    }
    if(protocol==='hold'&&!waiting){
      previous=strength;
      waiting=true;
      if(strength<close)probe(t,strength);
      else p.note='Close · checking';
      return;
    }
    const weaker=previous!==undefined&&strength<=previous;
    if(weaker)heading+=2*Math.PI/3;
    p.verdict=previous===undefined?'First sample':weaker?'Colder · turn':'Warmer · keep heading';
    previous=strength;
    waiting=false;
    if(strength>=close)call(t+12,true);
    else if(protocol==='hold')call(t+12);
    else probe(t,strength);
  }
  function listen(t,value){
    if(value>.04)lastPulse=t;
    if(samples.length||value>.04)samples.push({t:t/50,x:0,y:0,z:1+value});
    if(samples.length>75)samples=[];
    if(t-lastPulse!==8)return;
    const first=samples[0].t;
    const quiet=Array.from({length:51},(_,i)=>({t:first+(i-52)/50,x:0,y:0,z:1}));
    const read=taps.analyze(quiet.concat(samples),.04);
    if(read.events.length){
      samples=[];
      hear(t,read.goal,read.peaks.at(-1).value);
    }else if(samples.length>50)samples=[];
  }
  p.call=call;
  p.tick=(t,value)=>{
    if(!p.done)listen(t,value);
    const knock=outgoing[0]===t;
    if(knock){
      outgoing.shift();
      if(!outgoing.length){
        p.done=finishAfter;
        p.note=p.done?'Resting':'Listening for a reply';
      }else if(outgoing.length===2)p.note='Holding still';
    }
    let left=0,right=0;
    if(destination){
      const dx=destination[0]-ball.pos[0],dy=destination[1]-ball.pos[1];
      const r=Math.hypot(dx,dy), angle=Math.atan2(dy,dx)-ball.th;
      const err=Math.atan2(Math.sin(angle),Math.cos(angle));
      const turn=r<.012?0:clip(160*err-20*ball.yawRate,130);
      const drive=r>.012&&Math.abs(err)<.35?Math.max(-65,Math.min(85,900*r+12-410*ball.speed)):0;
      left=drive+turn;right=drive-turn;
      if(t>=stopAt||ball.hitWall||(r<.012&&ball.speed<.003)){
        destination=null;
        left=right=0;
        p.note='Listening again';
        if(protocol==='trade')call(t+12);
      }
    }
    energy.step([left,right],ball,twin.dt);
    ball.hitWall=false;
    ball.step(left,right);
    if(distance(p.trail.at(-1),ball.pos)>.012)p.trail.push(ball.pos);
    return knock;
  };
  return p;
}

export function duet(twin,taps,{seed=11,poses=starts(seed),protocol='hold',surface='smooth',first=0,mute=-1}={}){
  const pair=poses.map(p=>player(twin,taps,p,protocol));
  const waves=[];
  pair[first].call(10);
  let t=0,last=0;
  const world={pair,waves,contacts:0,get seconds(){return t*twin.dt;},
    get separation(){return distance(pair[0].ball.pos,pair[1].ball.pos);},
    get moves(){return pair[0].moves+pair[1].moves;},
    get status(){
      if(pair.every(p=>p.done))return 'rest';
      if(t-last>350)return 'quiet';
      if(this.moves>=48||t>=15000)return 'limit';
      return 'active';
    }};
  world.step=()=>{
    if(world.status!=='active')return;
    t++;
    const input=[0,0];
    for(const wave of waves){
      wave.radius=(t-wave.at)*twin.dt*4;
      const j=1-wave.id,pos=pair[j].ball.pos;
      if(!wave.received&&wave.radius>=distance(wave.pos,pos)){
        wave.received=true;
        if(surface!=='silent'&&mute!==wave.id)input[j]=taps.field(wave.pos,surface)(pos);
      }
    }
    while(waves.length&&waves[0].radius>2.6)waves.shift();
    pair.forEach((p,id)=>{
      if(p.tick(t,input[id])){
        last=t;
        waves.push({at:t,pos:p.ball.pos.slice(),radius:0,id,received:false});
      }
    });
    const [a,b]=pair.map(p=>p.ball),d=world.separation,overlap=2*twin.arena.radius-d;
    if(overlap>0){
      const n=d?b.pos.map((v,i)=>(v-a.pos[i])/d):[1,0];
      const inward=Math.min(0,n.reduce((s,v,i)=>s+v*(b.velocity[i]-a.velocity[i]),0));
      for(let i=0;i<2;i++){
        a.pos[i]-=n[i]*overlap/2;b.pos[i]+=n[i]*overlap/2;
        a.velocity[i]+=n[i]*inward/2;b.velocity[i]-=n[i]*inward/2;
      }
      world.contacts++;
    }
  };
  return world;
}
