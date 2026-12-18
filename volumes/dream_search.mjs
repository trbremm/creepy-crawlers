// Four parallel receptor addresses. A path adds one driver at each level.
import {tissue} from './voice.mjs';

export function grow({mesh,inputs,contacts,outputs,gene,search:g},saved,cut={}){
  const ear=tissue({...mesh,substeps:gene.clock});
  const hand=tissue({...mesh,substeps:gene.exit_ticks});
  const zeros=()=>inputs.map(()=>0);
  const sense=x=>ear.pulse(inputs,x,contacts,cut).map(v=>v/(mesh.damping*mesh.axial**4));
  const emit=x=>hand.pulse(contacts,x,outputs).map(v=>v/(mesh.damping*mesh.axial**2));
  let seed=gene.seed;
  const rand=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
  const bias=inputs.map(()=>g.tonic*rand());
  const fingers=inputs.map(()=>Array.from({length:g.drivers},(_,i)=>[rand(),i])
    .sort(([a],[b])=>a-b).map(x=>x[1]));
  const s=saved?structuredClone(saved):{
    traces:inputs.map(()=>[]), error:zeros(),
    // Coincidences between successive prediction errors, shared across rooms.
    links:Array.from({length:g.depth},()=>[0,1].map(()=>[g.prior,g.prior]))
  };
  if(s.traces.length!==4||s.links.length!==g.depth||s.traces.some(t=>t.length>g.depth))
    throw Error('bad search state');
  const current=i=>s.traces[i].at(-1)??1;
  function hear(i,bit){
    const x=zeros(); x[i]=bit;
    return Number(sense(x)[i]>.5);
  }
  function school(rows){
    for(const row of rows){
      let prev=1,err=0;
      row.forEach((value,k)=>{
        const bit=hear(k%4,value),next=Math.abs(bit-prev);
        s.links[k][err][next]++;
        prev=bit; err=next;
      });
    }
  }
  // Propagate expected contradiction through both possible future replies.
  // Imaginary errors never write to the real observation contacts.
  function imagine(k,h){
    // Two return addresses per hypothetical outcome. Backward propagation
    // through the lattice lets the next question influence this one.
    if(!h||k===g.depth)return zeros();
    const [match,miss]=h===1||cut.myopic?zeros():sense(imagine(k+1,h-1));
    const local=s.links[k].map(([same,flip])=>
      (same*match+flip*(1+miss))/(same+flip));
    return [...local,0,0];
  }
  function choose(horizon){
    const futures=[];
    const load=s.traces.map((t,i)=>{
      const k=t.length;
      if(k===g.depth)return -10;
      const e=cut.misroute?s.error[(i+1)%4]:s.error[i];
      const value=cut.wide?g.depth-k:cut.deep?k+1:
        (futures[k]??=imagine(k,horizon))[cut.silent?0:e];
      const cost=cut.rate?Math.min(horizon,g.depth-k):1;
      return value/cost+bias[i];
    });
    const drive=emit(cut.motor?zeros():load);
    const i=drive.indexOf(Math.max(...drive));
    if(drive[i]<.000001)return null;
    const k=s.traces[i].length;
    return {i,keys:fingers[i].slice(0,k+2),drive};
  }
  function learn({i,keys},value){
    if(keys.length!==s.traces[i].length+2)throw Error('noncontiguous probe');
    const before=current(i),bit=hear(i,value);
    const x=zeros(); x[i]=bit-before;
    const error=Number(Math.abs(emit(x)[i])>.5);
    s.error[i]=error;
    s.traces[i].push(bit);
    return {before,error};
  }
  function forecast(i,keys){
    const x=zeros();
    x[i]=s.traces[i][keys.length-2]??current(i);
    return Number(emit(x)[i]>.5);
  }
  return {school,choose,learn,forecast,save:()=>structuredClone(s)};
}

export function run({board,saved,rows,questions,cut}){
  const mind=grow(board,saved,cut);
  if(rows){ mind.school(rows); return mind.save(); }
  return questions.map(({i,keys})=>mind.forecast(i,keys));
}
