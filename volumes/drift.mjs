import {develop as cloud} from './hypercloud.mjs';
import {field} from '../docs/frankenbolt/tissue.mjs';

const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const zeros=n=>Array(n).fill(0);

// Local readouts learn the effect of recent efference on each axial velocity.
// The input correlation inverse is shared because every site gets the same taps.
export function develop(board,saved){
  const g=board.drift,d=2*g.taps+1,unit=board.body.drive, xyz=board.geometry.xyz;
  const axes=board.bonds.map(([a,b,l])=>[0,1].map(i=>(xyz[b][i]-xyz[a][i])/l));
  const {drift,...state}=saved??{};
  const core=cloud(board,saved?state:undefined);
  let time=state.time??null;
  const s=time===null?{
    P:zeros(d).map((_,i)=>zeros(d).map((_,j)=>i===j?1/g.ridge:0)),
    weights:axes.map(()=>zeros(d)),rest:zeros(axes.length),past:[],
    activity:zeros(board.part.weights.n),count:0
  }:structuredClone(drift);
  const xx=axes.reduce((a,[x])=>a+x*x,0),yy=axes.reduce((a,[,y])=>a+y*y,0);
  const xy=axes.reduce((a,[x,y])=>a+x*y,0);
  function recover(values){
    const x=axes.reduce((sum,u,i)=>sum+u[0]*values[i],0);
    const y=axes.reduce((sum,u,i)=>sum+u[1]*values[i],0);
    return [(yy*x-xy*y)/(xx*yy-xy*xy),(xx*y-xy*x)/(xx*yy-xy*xy)];
  }
  return {save:()=>({...core.save(),drift:structuredClone(s)}),sense(sample,cut={}){
    const dt=time===null ? .1:sample.t-time;
    time=sample.t;
    const intent=core.sense(sample,cut);
    const p=sample.ports??{};
    if(p.velocity && p.applied_roll){
      s.past.unshift(p.applied_roll.map(x=>x/unit));
      s.past.length=Math.min(g.taps,s.past.length);
    }else s.past=[];
    let prediction=null;
    if(s.past.length===g.taps){
      const features=[1,...s.past.flat()];
      const forecast=s.weights.map(w=>dot(w,features));
      prediction=recover(forecast);
      if(!cut.noLearn&&!cut.freeze&&!p.collision){
        const z=s.P.map(row=>dot(row,features)), denom=1+dot(features,z);
        const gain=z.map(x=>x/denom);
        s.P.forEach((row,i)=>row.forEach((v,j)=>row[j]=v-gain[i]*z[j]));
        s.weights.forEach((w,i)=>{
          const error=dot(axes[i],sample.velocity)-forecast[i];
          w.forEach((v,j)=>w[j]=v+gain[j]*error);
          s.rest[i]+=(1-Math.exp(-dt/g.relaxation_s))*(w[0]-s.rest[i]);
        });
        s.count++;
      }
    }
    const drift=recover(s.rest);
    // Oppose sustained prediction offsets through the learned local response.
    // No compass, selected heading, or knowledge of the floor enters this join.
    const recoil=[0,0];
    s.weights.forEach((w,i)=>{
      for(let j=1;j<d;j++)recoil[(j-1)%2]-=s.rest[i]*w[j];
    });
    const precision=1/s.P[0][0]-g.ridge;
    const load=precision/(precision+25);
    const feedback=recoil.map(x=>cut.noRead?0:g.coupling*load*unit*x/(.025+Math.hypot(...recoil)));
    let out;
    for(let i=0;i<2;i++){
      out=field(board.part,s.activity,intent.input,feedback);
      s.activity=out.next;
    }
    const speed=intent.speed===0||cut.motor?0:Math.hypot(...out.arrow);
    const heading=Math.atan2(out.arrow[1],out.arrow[0]);
    return {...intent,speed,heading,actions:{...intent.actions,roll:[speed,heading]},
      terrain:{drift,prediction,feedback,precision,count:s.count,unloaded:intent.actions.roll}};
  }};
}

