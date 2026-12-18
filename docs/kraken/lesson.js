// External tank stimuli only. The brain receives the pressure samples and
// light from actual food. This module never selects an arm or motor.
export function begin(sea,config,{world=1,second=6,swap=false,blocks=null,jitter=0,spacing=0,equal=false,odd='middle',keep=false,tide=null}={}){
  sea.foodCount=0;
  for(let i=0;i<8;i++)sea.place(i,[20+i,20]);
  sea.mj.mj_forward(sea.m,sea.d);
  sea.brain.lobes.flatMap(l=>l.rhythm).forEach((c,j)=>c.weights=config.weights[j].slice());
  const pulses=new Set(),flashes=new Map();
  let time=0;
  const stretch=d=>3+((d-20)*spacing+367)%35;
  const school=spacing?[-1,0,1].flatMap(dt=>[14,19,21,26].map((d,j)=>
    [stretch(d+dt),j===0||j===3?1:-1])):[[6,1],[11,-1],[13,-1],[18,1]];
  for(const [gap,direction] of school){
    pulses.add(time);
    pulses.add(time+gap);
    flashes.set(time+gap+4,world*direction);
    time+=gap+11;
  }
  const maturation=time;
  if(tide){
    for(let n=1;n<=(tide.count??4);n++){
      const bits=[3,3,4,4][(n-1)%4];
      const rule=(n>4&&n<=12?-1:1)*tide.convention;
      const age=time-maturation;
      pulses.add(time);
      for(let j=0;j<3;j++){
        pulses.add(time+((bits>>j)&1?14:19));
        time+=40;
        pulses.add(time);
      }
      flashes.set(time+4,(bits===3?1:-1)*world*rule*(age%2?-1:1));
      time+=11;
    }
    time+=tide.delay;
  }
  const start=time;
  const word={first:[21,12,16],last:[16,12,21],middle:[16,17,16]}[odd];
  const gaps=spacing?word.flatMap(d=>[stretch(d),40-stretch(d)]):blocks?blocks.flatMap(b=>b?[6,18]:[11,13]):[second,24-second,6,18,11];
  if(blocks){gaps[0]+=jitter;gaps[1]-=jitter;}
  const train=[0];
  pulses.add(time);
  for(const dt of gaps){time+=dt;pulses.add(time);train.push(time-start);}
  const release=time+4;
  function place(slot,a,r){
    const [x,z]=sea.center;
    a+=sea.d.qpos[2];
    sea.place(slot,[x+r*Math.cos(a),z+r*Math.sin(a)]);
  }
  let first=null;
  return {start,release,train,spacing,tide,maturation,
    before(){
      const t=sea.t;
      if(tide){
        sea.brain.cut.immature=t<maturation;
        sea.brain.cut.lock=t>=maturation;
        sea.brain.cut.noPulse=t>=start&&tide.mute;
      }
      if(spacing&&t>=start){
        sea.brain.cut.equal=equal;
        sea.brain.cut.keepTrace=keep&&t<release;
      }
      if(t>=start)sea.brain.cut.reverseValve=swap;
      if(flashes.has(t)){
        sea.foodCount=1;
        place(0,flashes.get(t)*1.285,2.1);
      }else if(flashes.has(t-1)){
        sea.foodCount=0;
        sea.place(0,[20,20]);
      }else if(t===release){
        if(tide?.fuel)sea.energy=Math.min(1,sea.energy+.25);
        sea.foodCount=2;
        const a=blocks||spacing?1.14:1.115,r=blocks||spacing?1.53:1.51;
        place(0,-a,r);place(1,a,r);
      }else return Number(pulses.has(t));
      sea.mj.mj_forward(sea.m,sea.d);
      return Number(pulses.has(t));
    },
    after(){
      if(first===null&&sea.t>release){
        const hits=[false,false];
        for(let n=0;n<sea.d.ncon;n++){
          const c=sea.d.contact.get(n);
          for(const j of c.geom)if(j===65||j===66)hits[j-65]=true;
          c.delete?.();
        }
        if(hits.some(Boolean))first=hits[0]&&hits[1]?'Both':hits[1]?'Upper':'Lower';
      }
      return first;
    }};
}
