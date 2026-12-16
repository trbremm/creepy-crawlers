import {advance,light,command,encode} from './prism_arena.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const {sin,cos,PI,hypot}=Math;
const cuts=['message','constant','applied_leds'];

export function trial(grow,boards,seed,restart=false){
  const phase=seed*2.39996323%(2*PI);
  const balls=[0,1].map(i=>({p:[i ? .55 : .07,.21+.09*sin(phase+i*PI)],
    v:[0,0],prev:[0,0],roll:[0,0],r:.036,tx:null,led:null}));
  const make=()=>boards.map(b=>grow(b));
  const brains=make(),rows=[];
  const controls=restart?{}:Object.fromEntries(cuts.map(c=>[c,make()]));
  const changed=Object.fromEntries(cuts.map(c=>[c,[0,0]]));
  for(let k=0;k<180;k++){
    const t=k/10;
    if(k===90&&restart){
      brains.forEach((brain,i)=>brains[i]=grow(boards[i],JSON.parse(JSON.stringify(brain.save()))));
    }
    const row=balls.map((b,i)=>{
      const velocity=b.v.slice(), acceleration=velocity.map((x,j)=>10*(x-b.prev[j]));
      const ports={velocity,acceleration,speed:[hypot(...velocity)],applied_roll:b.roll};
      if(b.tx)ports.applied_ir=b.tx;
      if(b.led)ports.applied_leds=b.led;
      const peer=balls[1-i].tx;
      if(peer)ports.message=[peer[0]];
      const packet={t,velocity,light:i?0:light(b.p,t,phase),ports};
      const eye={eye:i===1};
      const intent=brains[i].sense(packet,eye);
      const cmd=command(intent);
      for(const [name,pair] of Object.entries(controls)){
        const fork={...ports};
        if(name==='constant'){
          if(fork.message)fork.message=[3];
        }else delete fork[name];
        const alternative=command(pair[i].sense({...packet,ports:fork},eye));
        if(cmd.some((x,j)=>x!==alternative[j]))changed[name][i]++;
      }
      const {front,back,ir}=intent.actions;
      const rgb=front.concat(i?[0,0,back[2]]:back);
      b.drive={speed:cmd[0]/936,heading:cmd[1]*PI/180};
      b.roll=[cos(b.drive.heading)*b.drive.speed,sin(b.drive.heading)*b.drive.speed];
      b.prev=velocity;
      return {p:b.p,v:velocity,light:packet.light,rx:ports.message?.[0]??null,
              tx:encode(ir),cmd,rgb,led:b.led};
    });
    balls.forEach((b,i)=>{
      b.tx=row[i].tx;
      if(k%4===0)b.led=row[i].rgb;
    });
    const hits=new Set();
    advance(balls,t,phase,true,hits);
    rows.push({k,row,hits:[...hits]});
  }
  const end=brains.map(b=>b.save());
  if(!end[0].familiar.some(x=>x>0)||end[1].aster.writes!==179)throw Error('missing plasticity');
  return {seed,changed,rows,final:hash([end,balls]),trace:hash(rows)};
}
