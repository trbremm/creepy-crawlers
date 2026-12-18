// The only mutable learner. No specimen, parent list or example table.
import {tissue} from './voice.mjs';

export function investigator({gene:g,mesh,inputs,contacts,outputs},saved,cut={}) {
  const sense=tissue({...mesh,substeps:g.clock});
  const hand=tissue({...mesh,substeps:g.exit_ticks});
  const zeros=()=>inputs.map(()=>0);
  let seed=g.seed;
  const bias=inputs.map(()=>g.initial*((seed=(1664525*seed+1013904223)>>>0)/4294967296));
  const memory=saved?structuredClone(saved):{
    seed:g.seed, weights:Array.from({length:g.delays},()=>inputs.map(zeros)),
    fatigue:zeros(),echo:zeros()
  };
  if(g.threshold!==undefined && !saved)memory.excess=zeros();
  const vector=x=>Array.isArray(x)&&x.length===4&&x.every(v=>Number.isFinite(v)&&Math.abs(v)<100);
  if(memory.seed!==g.seed||!vector(memory.fatigue)||!vector(memory.echo)||
     memory.weights.length!==g.delays||!memory.weights.every(w=>w.length===4&&w.every(vector)))
    throw Error("invalid contact state");
  if(g.threshold!==undefined && !vector(memory.excess))throw Error("missing paired contacts");
  const field=p=>sense.pulse(inputs,p,contacts,cut).map(v=>v/(mesh.damping*mesh.axial**4));
  const emit=p=>hand.pulse(contacts,cut.motor?zeros():p,outputs).map(v=>v/(mesh.damping*mesh.axial**2));
  function forward(w,x) {
    return w.map(row=>row.reduce((s,v,i)=>s+v*x[i],0));
  }
  function choose(){
    // Receptor use inhibits another touch. Newly excited sites compete.
    const drive=emit(bias.map((b,i)=>1+b+g.salience*memory.echo[i]-g.inhibition*memory.fatigue[i]));
    return {drive,port:drive.indexOf(Math.max(...drive))};
  }
  function observe(rest,flash,arrivals){
    const base=field(rest);
    const change=p=>field(p).map((v,i)=>v-base[i]);
    const x=change(flash), y=arrivals.map(change);
    const energy=x.reduce((s,v)=>s+v*v,0);
    if(!energy)return;
    for(let d=0;d<g.delays;d++){
      const w=memory.weights[d];
      const estimate=forward(w,x);
      const inherited=d?forward(memory.weights[0],y[0]):zeros();
      // Local normalized prediction error. A late contact gets the
      // residual after propagation through already acquired fast contacts.
      w.forEach((row,j)=>{
        const error=y[d][j]-inherited[j]-estimate[j];
        x.forEach((v,i)=>{if(!cut.freeze)row[i]+=g.rate*error*v/energy;});
      });
    }
    memory.echo=y[0].map(Math.abs);
    x.forEach((v,i)=>{if(!cut.noFatigue)memory.fatigue[i]+=v*v;});
  }
  function pair(){
    if(!memory.excess)throw Error("no paired effector");
    const drive=emit(bias.map((b,i)=>b+memory.weights[0].reduce((s,w)=>s+Math.abs(w[i]),0)));
    const ports=drive.map((_,i)=>i).sort((a,b)=>drive[b]-drive[a]).slice(0,2);
    return {drive,ports};
  }
  function combine(x,i){
    return memory.excess && !cut.single?x+memory.excess[i]*Math.max(0,x-g.threshold):x;
  }
  function observePair(flash,arrival){
    const predicted=forward(memory.weights[0],field(flash));
    const actual=field(arrival);
    predicted.forEach((v,i)=>{
      const activity=Math.max(0,v-g.threshold);
      if(!cut.freeze)memory.excess[i]+=g.pair_rate*activity*(actual[i]-combine(v,i));
    });
  }
  function predict({background,clamps,steps,program}){
    const history=[clamps.map(v=>(v??background)-background)];
    const frames=[];
    for(let t=0;t<steps;t++){
      const drive=zeros();
      memory.weights.forEach((w,d)=>{
        if(d>t)return;
        forward(w,field(history[t-d])).forEach((v,i)=>drive[i]+=v);
      });
      const loads=emit(drive.map(combine));
      const holds=program?program[t+1]:clamps;
      const row=loads.map((v,i)=>holds[i]??Math.max(0,Math.min(1,background+v)));
      frames.push(row.map(v=>v<g.margin?0:v>1-g.margin?1:null));
      history.push(row.map(v=>v-background));
    }
    return frames;
  }
  return {choose,observe,pair,observePair,predict,save:()=>structuredClone(memory)};
}

// The forecast worker needs only a grown board, tissue state and questions.
export function run({board,saved,questions,cut}) {
  const mind=investigator(board,saved,cut);
  return questions.map(q=>mind.predict(q));
}
