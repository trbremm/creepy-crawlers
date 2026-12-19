import {tissue} from './voice.mjs';
import {step} from '../kraken/pressure_only.mjs';

// No surface, reward, episode index or next observation on the input port.
export function context(g,saved,cut={}){
  const field=tissue(g.mesh);
  const s=structuredClone(saved??{prediction:null,p:g.sites.map(()=>0),
    weights:g.ports.map(()=>0),pending:null});
  const taps=g.ports.map(i=>i+25);
  function observe(y){
    const forecast=s.prediction??y;
    const d=(y-forecast)/g.scale;
    if(s.pending&&!cut.freeze){
      const {x,error}=s.pending;
      const gain=g.learning*error*d/(.2+error*error*x.reduce((a,v)=>a+v*v,0));
      s.weights=s.weights.map((w,i)=>Math.max(-3,Math.min(3,w+gain*x[i])));
    }
    const p=step(g,s.p,[[0,d],[4,1]]);
    // Hold current and previous pressure together until both reach the valves.
    s.p=p;
    const q=step(g,p,[]);
    const ports=[q[2],q[3],q[5],p[4]];
    const x=field.pulse(g.ports,ports,taps);
    const drive=x.reduce((a,v,i)=>a+v*s.weights[i],0);
    const rate=cut.constant??Math.max(.01,Math.min(.99,g.base+g.depth*Math.tanh(drive)));
    s.prediction=forecast+rate*(y-forecast);
    s.pending={x,error:d};
    return {forecast,y,rate};
  }
  return {observe,save:()=>structuredClone(s)};
}
