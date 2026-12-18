import {tissue} from './voice.mjs';
import {sheet} from './fusion_sheet.mjs';

// Binary tree addresses are independent of array slots. Internal clocks,
// fatigue, credit, traces and contact ages all cross the join.
function fresh(id,start,size){
  return {id,start,size,cells:Array.from({length:8},()=>({w:0,on:false,age:0})),
          trace:Array(8).fill(0),forecast:0};
}
export function leaf(id){
  return {ids:[id],organs:[fresh(id,0,1)],sheets:[null]};
}
export function fuse(left,right){
  const n=left.ids.length,ids=left.ids.concat(right.ids);
  if(n!==right.ids.length||new Set(ids).size!==2*n||n>2)throw Error('invalid pair');
  const a=left.sensor,b=right.sensor;
  return structuredClone({ids,sheets:left.sheets.concat(right.sheets),
    organs:[...left.organs,...right.organs.map(o=>({...o,start:o.start+n})),fresh(ids.join(''),0,2*n)],
    sensor:{x:a.x.concat(b.x),v:a.v.concat(b.v),load:a.load.concat(b.load,Array(25).fill(0))}});
}
export function develop(board,saved,{cut=0,arm='local'}={}){
  const {ids,organs,sheets,sensor}=structuredClone(saved),n=ids.length;
  const mesh=board.stages[Math.log2(n)],g=board.tactile;
  if(!mesh||new Set(ids).size!==n||organs.length!==2*n-1||sheets.length!==n)
    throw Error('bad assembly');
  const lattice=tissue({...mesh,ports:[],edges:mesh.edges.map(([a,b,z,t])=>[a,b,z,t===cut&&cut!==0])},sensor);
  const edges=board.stages[0].edges.filter(([a,b])=>a>=150&&b>=150).map(([a,b])=>[a-150,b-150]);
  const sites=ids.map((_,i)=>Array.from({length:25},(_,j)=>175*i+150+j));
  const layers=sites.map((s,i)=>sheet({mesh,sites:s,edges,gene:board.temporal},sheets[i],arm));
  const rims=organs.map(o=>{
    if(o.id!==ids.slice(o.start,o.start+o.size).join(''))throw Error('lost identity');
    return mesh.inputs.map(k=>175*(o.start+o.size-1)+150+k);
  });
  function step({hits=[],touch}={},mode={}){
    for(const [i,k] of hits){
      if(!Number.isInteger(i)||i<0||i>=n||!mesh.boundary.includes(k))throw Error('bad receptor');
      lattice.excite(i*175+mesh.inputs[k]);
    }
    // The later signed touch is a sensory event on its own anatomical port.
    // Plasticity uses the previous tick. No class, source or clock enters the rule.
    if(touch&&!mode.freeze){
      const [index,sign]=touch,o=organs[index];
      if(!o||Math.abs(sign)!==1)throw Error('bad touch');
      const delta=sign-o.forecast;
      o.cells.forEach(c=>{ if(arm==='dense') c.on=true; });
      o.cells.forEach((c,j)=>{
        c.w=(1-g.leak)*c.w+g.rate*delta*o.trace[j];
        if(!mode.lock&&arm!=='dense'){
          if(!c.on&&Math.abs(c.w)>=g.grow)c.on=true;
          if(c.on&&Math.abs(c.w)<g.prune&&arm!=='retain')c.on=false;
        }
        c.age=c.on?c.age+1:0;
      });
    }
    lattice.step({},{split:!!cut,freeze:mode.freezeLoad});
    const history=layers.map((l,i)=>l.step(lattice.displacement(sites[i]),
      mode.protect?{...mode,freeze:true}:mode));
    const readings=organs.map((o,i)=>{
      const x=lattice.displacement(rims[i]);
      const taps=x.map((v,k)=>mesh.coupling*Math.tanh(v-x[(k+4)%8]));
      const norm=Math.max(g.floor,Math.hypot(...taps));
      o.trace=taps.map(v=>Math.max(0,v)/norm);
      o.forecast=o.cells.reduce((s,c,k)=>s+(c.on?c.w*o.trace[k]:0),0);
      return {taps,forecast:o.forecast};
    });
    return {readings,history};
  }
  return {step,save:()=>({ids:ids.slice(),organs:structuredClone(organs),
    sensor:lattice.save(),sheets:layers.map(l=>l.save())})};
}
