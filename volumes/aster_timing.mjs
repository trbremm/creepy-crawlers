import {develop as aster} from './aster.mjs';
import {glands} from './aster_glands.mjs';

const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const vector=(v,n)=>Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);

// The previous experienced face is an ephemeral shadow of one omitted write.
// Only a receptor delay persists. The action pathway remains Aster's.
export function develop(board,saved,memory){
  const g=board.timing, a=board.aster, xyz=board.geometry.xyz;
  const axes=board.bonds.map(([u,v,l])=>[0,1].map(k=>(xyz[v][k]-xyz[u][k])/l));
  const n=axes.length;
  const {glands:old,timing,...base}=saved??{};
  if(saved&&(!old||!timing))throw Error('missing timing checkpoint');
  const caps=glands(board,old);
  const s=saved?structuredClone(timing):{weights:Array(7).fill(0),shadow:null,tag:null};
  if(!vector(s.weights,7)||s.weights.some(v=>Math.abs(v)>g.limit)||
    !(s.shadow===null&&s.tag===null||vector(s.tag,7)&&s.shadow?.length===n&&
      s.shadow.every(r=>vector(r,1+2*a.order))))throw Error('invalid phase memory');
  let gate;
  const organ={read:()=>gate,settle:caps.settle};
  const core=aster(board,saved?base:undefined,organ);
  return {save:()=>({...core.save(),glands:structuredClone(caps.state),timing:structuredClone(s)}),
    sense(sample,cut={}){
      gate=caps.read(cut);
      const before=core.save(),last=before.aster.last,p=sample.ports??{};
      const valid=last&&vector(p.applied_roll,2)&&vector(p.velocity,2)&&
        !cut.disconnected&&!cut.memory&&!['applied_roll','velocity'].includes(cut.sensor);
      if(!valid){
        if(!cut.freeze)s.tag=s.shadow=null;
        return core.sense(sample,cut);
      }
      const dt=sample.t-before.time, lag=Math.exp(-dt/a.tau);
      const theta=Math.atan2(...p.applied_roll.slice().reverse())-Math.atan2(last[1],last[0]);
      const key=[1];
      for(let j=1;j<=a.order;j++)key.push(Math.cos(j*theta),Math.sin(j*theta));
      const residual=last.map((v,j)=>(p.velocity[j]-lag*v-(1-lag)*p.applied_roll[j])/board.body.drive);
      const target=axes.map(axis=>dot(axis,residual));
      const face=before.aster.even.map((row,i)=>row.map((v,j)=>v-before.aster.odd[i][j]));
      const read=gate.gains.map(v=>cut.forecast?0:v[2]);
      const error=w=>target.reduce((sum,y,i)=>sum+(y-read[i]*dot(w[i],key))**2,0)/n;
      const actual=error(face), omitted=s.shadow?error(s.shadow):actual;
      const credit=(omitted-actual)/(omitted+actual+g.floor);
      const delta=caps.state[0].phase-caps.state[1].phase;
      // The forecast is already determined. Current sensation can only gate its write.
      const features=[1,key[1],key[2],Math.tanh(10*Math.sqrt(actual)),
                      gate.strain,gate.habit,Math.cos(delta)];
      const norm=Math.sqrt(dot(features,features));
      const x=features.map(v=>v/norm);
      const phase=delta+dot(s.weights,x);
      const gain=cut.steady?1:1+g.depth*Math.cos(phase);
      if(!cut.parent){
        for(const v of gate.gains)v[1]=gain;
        gate.first=gate.gains[0];
      }
      if(!cut.freeze){
        if(memory){
          memory.update({s,cut,key,face,read,target,actual,gain,t:sample.t,
                         tag:x.map(v=>-Math.sin(phase)*v)});
        }else if(s.tag&&!cut.lock&&!cut.parent&&!cut.steady){
          const step=g.rate*(cut.reverse?-credit:credit);
          s.weights=s.weights.map((v,j)=>Math.max(-g.limit,Math.min(g.limit,v+step*s.tag[j])));
        }
        s.tag=x.map(v=>-Math.sin(phase)*v);
        s.shadow=face;
      }
      const r=core.sense(sample,cut);
      if(Math.abs(actual-r.aster.error)>1e-10)throw Error('forecast mismatch');
      r.timing={delta,phase,gain:cut.parent?null:gain,credit,actual,omitted,
                shift:phase-delta};
      if(cut.record)r.replay={read,target,key,face};
      return r;
    }};
}
