// Local pressure only. The previous tick supplies every inter-lobe read.
import {chambers} from './power_cells.mjs';

const geometry=new WeakMap();
export function chamber(state,g,a,b,kind='junction'){
  if(!geometry.has(state))geometry.set(state,chambers({kind},g.mobility,state));
  const [x,y,z]=state.volume??[1,1,1];
  state.volume=geometry.get(state).step([1+a-x,1+b-y,1-z]);
  return g.gauge*(1-state.volume[2]);
}

export function stimulate(lobes,g,cut){
  const prior=lobes.map(l=>l.cavity?.signal??0);
  return lobes.map((l,i)=>{
    const u=l.cavity??={wall:{},left:{},right:{},base:0};
    const [now,last]=l.history;
    const pulse=now.reduce((s,v,j)=>s+Math.abs(v-last[j]),0)/(2*now.length);
    const fluid=l.fluid?l.fluid.fast-l.fluid.slow:0;
    const near=(prior[(i+7)%8]+prior[(i+1)%8])/2;
    const error=l.retention?.error??0;
    u.a=g.scale*Math.tanh(g.activity*pulse+fluid);
    u.b=g.scale*Math.tanh((cut.noTastePressure?0:g.taste*error)+(cut.isolate?0:g.spread*near));
    u.gauge=cut.additive?chamber(u.left,g,u.a,0)+chamber(u.right,g,0,u.b):
      chamber(u.wall,g,u.a,u.b);
    u.base+=g.adapt*(u.gauge-u.base);
    u.signal=Math.tanh(u.gauge-u.base);
    return cut.noPressure?0:g.gain*u.signal;
  });
}
