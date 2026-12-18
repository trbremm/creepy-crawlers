// A shared hormone, with the producing contacts stored in their lobes.
// The pupil samples its own neural changes. No tick, trial ID or bearing.
import {advance} from './routes.js';
const dot=(a,b)=>a.reduce((s,v,j)=>s+v*b[j],0);
export function regulate(lobes,g,s,mean,cut){
  const gene=g.retention;
  const pulse=s.pulse??0,light=mean>.001;
  for(const l of lobes)l.retention??={w:Array(32).fill(0),active:false,level:g.persist};
  const cells=lobes.map(l=>l.retention);
  if(gene.expect)for(const [i,c] of cells.entries()){
    if(c.forecast)predict(c, gene.expect, s.taste?.[i]??0, cut);
  }
  if(gene.taste&&s.taste){
    for(const [i,c] of cells.entries()){
      if(!cut.noGlandLearning&&c.phase){
        const value=gene.taste.unit&&!cut.noReserveCredit
          ?Math.abs(s.taste[i])*(c.depletion-s.depletion)/gene.taste.unit
          :s.taste[i];
        const change=gene.taste.rate*value*(c.eligible??0);
        c.w=c.w.map((v,j)=>Math.max(-2,Math.min(2,v*(1-gene.taste.turnover)+change*c.phase[j])));
      }
      c.eligible=0;
    }
  }
  if(pulse&&!cells[0].active){
    let norm=0;
    lobes.forEach(({history:h,channel},i)=>{
      const c=cells[i];
      if(gene.taste?.unit)c.depletion=s.depletion;
      c.phase=h[0].map((v,j)=>v-h[1][j]);
      norm+=dot(c.phase,c.phase);
      c.slow=structuredClone(channel);
      c.fast=structuredClone(channel);
      c.active=true;
    });
    let signal=0;
    for(const c of cells){
      c.phase=c.phase.map(v=>v/Math.sqrt(norm+1e-12));
      signal+=dot(c.phase,c.w);
    }
    const x=cut.invertPulse?-signal:cut.noPulse?0:signal;
    const level=gene.short+(1-gene.short)/(1+Math.exp(-gene.slope*x));
    for(const c of cells)c.level=cut.fixedRetention??level;
  }
  if(!cells[0].active)return null;
  cells.forEach((c,i)=>{
    // Shadow currents are eligible to teach the gland, never to drive arms.
    advance(c.slow,g,pulse,s.eye[i],{lock:true},mean,1);
    advance(c.fast,g,pulse,s.eye[i],{lock:true},mean,gene.short);
  });
  if(light){
    for(const [i,c] of cells.entries()){
      const slope=Math.tanh(c.slow.drive)-Math.tanh(c.fast.drive);
      const credit=(s.eye[i]-mean)*slope;
      if(gene.taste)c.eligible=slope;
      else if(!cut.noGlandLearning)c.w=c.w.map((v,j)=>Math.max(-2,Math.min(2,v+gene.learning*credit*c.phase[j])));
      if(gene.expect)c.launch=true;
      c.active=false;
      delete c.fast;delete c.slow;
    }
  }
  return cells[0].level;
}

// A single travelling pulse addresses successive synapses. Weight changes
// are read only at the next pressure onset. The lab never supplies a lag.
export function launch(c,g,flow){
  c.launch=false;
  c.forecast??=Array(g.sites).fill(0);
  c.wave={site:0,flow,phase:c.phase,eligible:c.eligible};
}
export function predict(c,g,taste,cut){
  const u=c.wave;
  c.error=c.predicted=c.credit=0;
  if(!u||u.site>=g.sites)return;
  const j=u.site++;
  c.predicted=u.flow*c.forecast[j];
  c.error=Math.max(0,taste)-c.predicted;
  if(!cut.freezeForecast)c.forecast[j]+=g.rate*u.flow*c.error;
  if(cut.blockError||cut.noGlandLearning)return;
  c.credit=g.gain*u.flow*c.error*u.eligible;
  if(c.credit)c.w=c.w.map((v,k)=>Math.max(-2,Math.min(2,v+c.credit*u.phase[k])));
}
