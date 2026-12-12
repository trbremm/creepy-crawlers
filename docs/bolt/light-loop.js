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
    const lux=scene==='uniform'?310:lamps.reduce((s,[x,y,p],j)=>{
      if(off&&j===0)return s;
      const r2=(pos[0]-x)**2+(pos[1]-y)**2;
      return s+p/(1+r2/2.15**2)**1.5;
    },45);
    const angle=Math.atan2(pos[1]-prev[1],pos[0]-prev[0]);
    const reading={step:stride*(scale+.02*noise()),
      yaw:angle+sign*travel*drift*Math.PI/1800+.022*noise(),lux:lux+3*noise()};
    path.push({pos,pass,off,reading});
    prev=pos;
  }
  return {lamps,path,start};
}

// Match each observation against a survey using only scalar light history.
// No coordinates or magnetic heading enter the light search.
export function localizer(mode='trail'){
  const map=[],recent=[];
  const n=mode==='single'||mode==='strict'?1:12;
  let pos=[0,0],bias=0,streak=0,previous=-1,cooldown=0;
  return function observe({step,yaw,lux},survey){
    pos=move(pos,step,yaw+bias);
    if(survey){
      map.push({pos,yaw,lux});
      return {pos,bias};
    }
    recent.push(lux);
    if(recent.length>n)recent.shift();
    if(mode==='dead'||recent.length<n)return {pos,bias};
    let best=Infinity,index=-1;
    const losses=[];
    for(let i=n-1;i<map.length;i++){
      let loss=0;
      for(let j=0;j<n;j++)loss+=(map[i-j].lux-recent[n-1-j])**2;
      const score=Math.sqrt(loss/n);
      losses[i]=score;
      if(score<best){best=score;index=i;}
    }
    const rival=losses.reduce((v,e,i)=>Math.abs(i-index)>5?Math.min(e,v):v,Infinity);
    const accepted=best<10&&(mode==='single'||rival-best>4);
    streak=accepted?(Math.abs(index-previous-1)<=1?streak+1:1):0;
    previous=index;
    let match;
    cooldown--;
    if((mode==='single'?accepted:streak>=3)&&cooldown<=0){
      const candidate=map[index];
      const correction=wrap(candidate.yaw-yaw-bias);
      if(dist(pos,candidate.pos)<1.2&&Math.abs(correction)<.7){
        pos=add(pos,candidate.pos.map((v,k)=>(v-pos[k])*.65));
        bias+=.4*correction;
        match=index;
        cooldown=8;
      }
    }
    return {pos,bias,match,best,index};
  };
}

export function replay(options,mode='trail'){
  const room=apartment(options),estimate=localizer(mode),dead=localizer('dead');
  for(const frame of room.path){
    const scan=frame.pass===0;
    const r=estimate(frame.reading,scan);
    frame.raw=add(room.start,dead(frame.reading,scan).pos);
    frame.fixed=add(room.start,r.pos);
    frame.error=dist(frame.fixed,frame.pos);
    frame.before=dist(frame.raw,frame.pos);
    frame.match=r.match;
    if(r.match!==undefined)frame.alias=dist(frame.pos,room.path[r.match].pos)>.4;
  }
  return room;
}
