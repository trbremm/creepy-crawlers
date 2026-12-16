// Yin (Spark founder) and Yang (Yang founder), each with a talking organ, on an open floor twin.
// Thread "See if interference makes the Spheros invent language" (claude:n0rrc6, 2026-12-16).
// The world supplies: which sector is lit (Yin's compass, Yang's food) and which is warm (Yang's
// compass, Yin's food); a bell that marks each round; the air between them; a shared energy store.
// It never supplies a code meaning, a choice or a reward to a weight. Named scaffold: during the
// roll the host drives each ball at fixed speed along the heading its organ wants ("steer").
import {DEFAULT,freeRollVelocity} from '../docs/sphero/twin.mjs';
import {develop as effort} from '../volumes/effort.mjs';
import {develop as yang} from '../volumes/yang.mjs';
import {develop as talk,pitch} from '../volumes/talk.mjs';
import engine from '../docs/memory/engine.js';
import {createHash} from 'node:crypto';

const hash=v=>createHash('sha256').update(JSON.stringify(v)).digest('hex');
const {cos,sin,atan2,hypot,PI,floor,min,round}=Math;
const WANDER=3, ROLL=5, STEER=80;          // ticks, ticks, speed units (sim only; the hardware cap is 20)
const command=o=>[min(20,round(o.speed*936)),round(o.heading*180/PI)];

// the shipped ring-memory wrapper (pandora/rings.mjs), around each founder's own volume
function withRings(dev){
  return (board,saved)=>{
    const {gene,consts,part}=board.memory;
    engine.load(consts);
    const {rings,...state}=saved??{};
    const core=dev(board,saved?state:undefined);
    const cells=gene.axes.map((_,i)=>{
      const cell=new engine.BitRing(part,gene.slices);
      if(rings){cell.ha.set(rings[i][0]);cell.hb.set(rings[i][1]);}
      return cell;
    });
    return {
      sense(sample,cut={}){
        const ports={...sample.ports};
        const memory=cells.flatMap((cell,i)=>cell.step(Math.tanh(sample.velocity[i]/gene.write_scale)));
        if(!cut.rings)ports.ring_memory=memory;
        return {...core.sense({...sample,ports},cut),memory};
      },
      save(){return {...core.save(),rings:cells.map(c=>[Array.from(c.ha),Array.from(c.hb)])};}
    };
  };
}
const parents={spark:withRings(effort),yang:withRings((b,s)=>yang(b,s))};
export const grow=(board,saved)=>talk(board,saved,parents[board.talk.founder]);

function rng(state){return {next(){state=(state+0x6D2B79F5)|0;let t=Math.imul(state^(state>>>15),1|state);
  t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296;},get state(){return state;}};}
function gauss(r){let u=0;while(u===0)u=r.next();return Math.sqrt(-2*Math.log(u))*cos(2*PI*r.next());}

// channel: relay (each hears only the other) or air (each hears the sum). cut: deaf air, shuffle.
export function run(boards,{seed,channel,rounds,restartAt=null,eval:evalRounds=0,cut=null,noise=.15,saved=null,freeze=false,noCopy=false,block=2000}){
  const organCut={...(freeze?{talkFreeze:true}:{}),...(noCopy?{noCopy:true}:{})};
  if(!['relay','air'].includes(channel))throw Error('channel');
  const g=boards[0].talk, K=g.sectors, T=g.ticks, LEARN=T+ROLL, LEN=WANDER+LEARN+1;
  let world=saved?.world??{rng:seed*104729+7,t:0,energy:0,balls:[0,1].map(i=>({p:[i?.3:-.3,0],v:[0,0],prev:[0,0],roll:[0,0],tx:null}))};
  let brains=boards.map((b,i)=>grow(b,saved?.brains[i]));
  const r=rng(world.rng);
  const curve=[];let blockFed=0;
  const tally={rounds:0,fed:[0,0],says:[[],[]],eyes:[[],[]],wants:[[],[]],foods:[[],[]]};
  const cfg=[{...DEFAULT,motorTau:.21},{...DEFAULT,motorTau:.18}];
  let checkpoint=null;
  for(let n=0;n<rounds;n++){
    if(restartAt!==null&&n===restartAt){ // save both living brains and the world, rebuild from the saved data only
      const snap=JSON.parse(JSON.stringify({brains:brains.map(b=>b.save()),world:{...world,rng:r.state}}));
      checkpoint=hash(snap);
      brains=boards.map((b,i)=>grow(b,snap.brains[i]));
    }
    const light=floor(r.next()*K), warm=floor(r.next()*K); // light feeds Yang, warmth feeds Yin
    const start=world.balls.map(b=>b.p.slice());
    let spoken=[null,null], heard=[[0,0],[0,0]], wants=[null,null];
    const cur=[[],[]];
    for(let k=0;k<LEN;k++){
      const bell=k<WANDER?null:k-WANDER;
      const rowTx=[null,null];
      world.balls.forEach((b,i)=>{
        const velocity=b.v.slice(),acceleration=velocity.map((x,j)=>10*(x-b.prev[j]));
        const ports={velocity,acceleration,speed:[hypot(...velocity)],applied_roll:b.roll,energy:[world.energy]};
        if(b.tx)ports.applied_ir=b.tx;
        if(bell!==null){
          ports.bell=bell;
          if(bell===0)ports.compass=Array.from({length:K},(_,j)=>+(j===(i===0?light:warm)));
          if(bell>=1&&bell<=T)ports.air=heard[i];
          if(bell===LEARN)ports.learn_now=true;
        }
        const intent=brains[i].sense({t:world.t,velocity,light:35,ports},organCut);
        let cmd=command(intent);
        if(bell!==null&&bell<T)cmd=[0,cmd[1]];                       // hold still while talking
        if(intent.want!==null&&intent.want!==undefined&&bell>=T&&bell<LEARN){ // steer scaffold
          wants[i]=intent.want; cmd=[STEER,round(intent.want*360/K)];
        }
        b.drive={speed:cmd[0]/936,heading:cmd[1]*PI/180};
        b.roll=[cos(b.drive.heading)*b.drive.speed,sin(b.drive.heading)*b.drive.speed];
        b.prev=velocity;
        const ir=intent.actions.ir;
        rowTx[i]=ir&&ir.slice(1).some(Boolean)?[ir[0]>>5,...ir.slice(1)]:null;
        if(bell!==null&&bell<T)spoken[i]=rowTx[i];
      });
      // the air: what was sent this tick reaches the ears on the next tick
      world.balls.forEach((b,i)=>b.tx=rowTx[i]);
      if(bell!==null&&bell<T){
        let w=rowTx.map(tx=>tx?pitch(g,tx[0]):[0,0]);
        if(cut==='shuffle')w=rowTx.map(tx=>tx?pitch(g,floor(r.next()*g.pitches)):[0,0]); // timing kept, pitch scrambled
        heard=[0,1].map(i=>{
          const nz=[noise*gauss(r),noise*gauss(r)];
          if(cut==='deaf')return nz;
          const src=channel==='relay'?w[1-i]:[w[0][0]+w[1][0],w[0][1]+w[1][1]];
          return [src[0]+nz[0],src[1]+nz[1]];
        });
        rowTx.forEach((tx,i)=>cur[i].push(tx?tx[0]:'-'));
      }
      for(let sub=0;sub<20;sub++)world.balls.forEach((b,i)=>{
        b.v=freeRollVelocity(b.v,b.drive,cfg[i]);b.p=b.p.map((v,j)=>v+b.v[j]*DEFAULT.dt);});
      world.t=round((world.t+.1)*10)/10;
      if(bell===LEARN-1){ // feeding is judged from where each body actually went during the roll
        const fed=[0,1].map(i=>{
          const d=[world.balls[i].p[0]-start[i][0],world.balls[i].p[1]-start[i][1]];
          if(hypot(...d)<.005)return 0;
          const ang=(atan2(d[1],d[0])+2*PI)%(2*PI),sector=round(ang/(2*PI/K))%K;
          return +(sector===(i===0?warm:light));
        });
        blockFed+=(fed[0]+fed[1])/2; if((n+1)%block===0){curve.push(round(blockFed/block*1000)/1000);blockFed=0;}
        world.energy=round((world.energy+(fed[0]+fed[1])/2)*1e9)/1e9;
        if(n>=rounds-evalRounds){tally.rounds++;tally.fed[0]+=fed[0];tally.fed[1]+=fed[1];
          tally.says[0].push(cur[0].join('.'));tally.says[1].push(cur[1].join('.'));
          tally.eyes[0].push(light);tally.eyes[1].push(warm);tally.wants[0].push(wants[0]);tally.wants[1].push(wants[1]);}
      }
    }
  }
  const final=JSON.parse(JSON.stringify({brains:brains.map(b=>b.save()),world:{...world,rng:r.state}}));
  return {curve,tally,
          checkpoint,final:hash(final),state:evalRounds?null:final,learned:final.brains.map(b=>b.talk.rounds)};
}
