import {DEFAULT,freeRollVelocity} from '../docs/sphero/twin.mjs';
import {createHash} from 'node:crypto';

const hash=v=>createHash('sha256').update(JSON.stringify(v)).digest('hex');
const {sin,cos,hypot,PI}=Math;
const size=[.62,.42], r=DEFAULT.radius;
const round=x=>Math.round(x*1e6)/1e6;
const command=o=>[Math.min(20,Math.round(o.speed*936)),Math.round(o.heading*180/PI)];
const different=(a,b)=>a.some((x,i)=>x!==b[i]);
const norm=(a,b)=>hypot(a[0]-b[0],a[1]-b[1]);

// The same eight channels and four enable bits as the stationary bench.
export function encode([byte,...bits]){
  return bits.some(Boolean)?[byte>>5,...bits]:null;
}

export function scenery(t,phase){
  return [
    {p:[.31,.10],v:[0,0],r:.033},
    {p:[.31,.32],v:[0,0],r:.033},
    ...[0,1].map(i=>{
      const a=2.3*t+phase+i*PI;
      return {p:[.17+.28*i,.21+.095*sin(a)],v:[0,.2185*cos(a)],r:.029};
    })
  ];
}

// Frictionless normal impulse, equal ball masses, prescribed obstacle motion.
export function contact(a,b,fixed){
  const d=norm(a.p,b.p), depth=r+b.r-d;
  if(depth<=0)return false;
  if(!d)throw Error('coincident centres');
  const n=a.p.map((x,k)=>(x-b.p[k])/d);
  const approach=n.reduce((s,x,k)=>s+x*(a.v[k]-b.v[k]),0);
  const share=fixed?1:.5, impulse=-1.42*Math.min(0,approach)*share;
  for(let k=0;k<2;k++){
    a.p[k]+=n[k]*depth*share;
    a.v[k]+=n[k]*impulse;
    if(!fixed){
      b.p[k]-=n[k]*depth*share;
      b.v[k]-=n[k]*impulse;
    }
  }
  return true;
}

function advance(balls,t,phase,busy,hits){
  for(let step=1;step<=20;step++){
    const now=t+step*DEFAULT.dt;
    const stones=busy?scenery(now,phase):[];
    for(const [i,b] of balls.entries()){
      const [x,y]=b.p;
      const gust=busy && (now+.1*phase)%2.4<.55;
      const wind=busy?[.23*cos(2*now+phase+8*y),.23*sin(1.7*now+phase+7*x)]:[0,0];
      if(gust)wind[0]+=.52*Math.sign(sin(1.31*now+phase));
      const drag=busy&&sin(32*x)*cos(34*y)>0?5:0;
      b.v=freeRollVelocity(b.v,b.drive,{...DEFAULT,motorTau:i ? .18 : .21},drag,wind);
      b.p=b.p.map((v,k)=>v+b.v[k]*DEFAULT.dt);
    }
    for(let pass=0;pass<12;pass++){
      for(const b of balls){
        for(const [i,s] of stones.entries())
          if(contact(b,s,true))hits.add(i<2?'post':'bumper');
        for(let k=0;k<2;k++){
          const side=b.p[k]<r?-1:b.p[k]>size[k]-r?1:0;
          if(side){
            b.p[k]=side<0?r:size[k]-r;
            if(side*b.v[k]>0)b.v[k]*=-.42;
            hits.add('wall');
          }
        }
      }
      if(contact(...balls,false))hits.add('peer');
      if(balls.every(b=>b.p.every((x,k)=>x>=r-1e-6&&x<=size[k]-r+1e-6)&&
        stones.every(s=>norm(b.p,s.p)>=r+s.r-1e-6)))break;
      if(pass===11)throw Error('unresolved contact');
    }
  }
}

function light(p,t,h){
  const spots=[[.31+.25*cos(t+h),.21+.15*sin(2*t)],
               [.31+.25*sin(2*t-h),.21+.15*cos(t+h)]];
  return 4+spots.reduce((s,q,i)=>s+(sin((4+i)*t+h)>0?800:80)*
    Math.exp(-100*norm(p,q)**2),0);
}

export function run(grow,board,{seed,mode,steps=180,restart=false}){
  const phase=seed*2.39996323%(2*PI),busy=mode!=='quiet';
  const balls=[0,1].map(i=>({p:[i ? .55 : .07,.21+.09*sin(phase+i*PI)],
    v:[0,0],prev:[0,0],roll:[0,0],r,tx:null}));
  const brains=balls.map(()=>grow(board)),rows=[],packets=[[],[]];
  const cells=new Set(),contacts={wall:0,post:0,bumper:0,peer:0};
  let checkpoint,travel=0,stalled=0;
  for(let k=0;k<steps;k++){
    const t=k/10;
    if(restart&&k===Math.floor(steps/2)){
      checkpoint=hash([brains.map(b=>b.save()),balls]);
      brains.forEach((b,i)=>brains[i]=grow(board,JSON.parse(JSON.stringify(b.save()))));
    }
    const row=balls.map((b,i)=>{
      const velocity=b.v.slice(), acceleration=velocity.map((x,j)=>10*(x-b.prev[j]));
      const ports={velocity,acceleration,speed:[hypot(...velocity)],applied_roll:b.roll};
      if(b.tx)ports.applied_ir=b.tx;
      const peer=balls[1-i].tx;
      if(peer&&mode!=='mute')ports.message=[mode==='constant'?3:peer[0]];
      const packet={t,velocity,light:i?0:busy?light(b.p,t,phase):35,ports};
      packets[i].push(packet);
      const intent=brains[i].sense(packet);
      const cmd=command(intent);
      b.drive={speed:cmd[0]/936,heading:cmd[1]*PI/180};
      b.roll=[cos(b.drive.heading)*b.drive.speed,sin(b.drive.heading)*b.drive.speed];
      b.prev=velocity;
      cells.add(b.p.map(x=>Math.floor(x/.04)).join(','));
      return {p:b.p.map(round),v:velocity.map(round),light:round(packet.light),
        rx:ports.message?.[0]??null,tx:encode(intent.actions.ir),cmd};
    });
    // Commit both sends together. Neither can reach the peer on the same tick.
    balls.forEach((b,i)=>b.tx=row[i].tx);
    const start=balls.map(b=>b.p),hits=new Set();
    advance(balls,t,phase,busy,hits);
    for(const key of hits)contacts[key]++;
    balls.forEach((b,i)=>{
      const d=norm(start[i],b.p);
      travel+=d;
      if(b.drive.speed&&d<.001)stalled++;
    });
    rows.push({k,row,hits:[...hits]});
  }
  const end=brains.map(b=>b.save());
  if(end.some(s=>s.aster.writes!==steps-1||s.prism.evictions))throw Error('learning');
  const stats={seed,mode,cells:cells.size,travel:round(travel),stalled,contacts,
    first:rows[0].row.map(r=>r.cmd),channels:Array(8).fill(0),silent:0,
    final:hash([end,balls]),trace:hash(rows)};
  for(const {row} of rows)for(const b of row)
    if(b.tx)stats.channels[b.tx[0]]++;else stats.silent++;
  if(mode==='live'&&!restart){
    for(const cut of ['mute','constant']){
      const copies=balls.map(()=>grow(board));
      let changed=0,first=null;
      rows.forEach(({row},k)=>row.forEach((b,i)=>{
        const packet=packets[i][k],ports={...packet.ports};
        if(cut==='mute')delete ports.message;
        else if(ports.message)ports.message=[3];
        const cmd=command(copies[i].sense({...packet,ports}));
        if(different(b.cmd,cmd)){
          changed++;
          first??={k,i,original:b.cmd,alternative:cmd};
        }
      }));
      stats[cut]={changed,first};
    }
  }
  return {stats,rows,checkpoint};
}

export {advance, light, command};
