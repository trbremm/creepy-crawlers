import {develop as aster} from './aster.mjs';

const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
const clip=x=>Math.min(1,Math.max(0,x));
const turn=2*Math.PI;

export function glands(board,saved){
  const g=board.caps, xyz=board.geometry.xyz, n=xyz.length;
  const cells=xyz.map((_,i)=>i);
  const links=xyz.map(x=>{
    const row=xyz.map(y=>Math.exp(-Math.hypot(...x.map((v,k)=>v-y[k]))/g.reach));
    const sum=row.reduce((a,b)=>a+b,0);
    return row.map(v=>v/sum);
  });
  const ends=cells.map(i=>board.bonds.flatMap(([a,b],k)=>a===i||b===i?[k]:[]));
  const caps=[1,-1].map(sign=>cells.filter(i=>ends[i].length).sort((i,j)=>sign*(xyz[j][2]-xyz[i][2]))
    .slice(0,Math.round(n*g.fraction)));
  const zeros=()=>Array(n).fill(0);
  function spread(field,release){
    return links.map((row,i)=>g.diffusion*row.reduce((s,w,j)=>s+w*field[j],0)
      +(1-g.diffusion)*release[i]);
  }
  const unit=caps.map(cap=>{
    let field=zeros();
    const source=cells.map(i=>Number(cap.includes(i)));
    for(let k=0;k<160;k++) field=spread(field,source);
    return field;
  });
  const state=saved?structuredClone(saved):caps.map(()=>({
    gain:Array(n).fill(1),previous:zeros(),fluid:zeros(),phase:0
  }));
  function valid(a,max){
    return Array.isArray(a)&&a.length===n&&a.every(x=>Number.isFinite(x)&&x>=0&&x<=max);
  }
  if(state.length!==2||state.some(s=>!valid(s.gain,2)||!valid(s.previous,1)||
    !valid(s.fluid,2)||!Number.isFinite(s.phase)))throw Error('invalid gland state');

  return {state,read(cut){
    // Use only yesterday's fluids and phases for the current forecast.
    const delta=state[0].phase-state[1].phase;
    const gate=cut.steady ? .5 : (1+(cut.invert?-1:1)*Math.cos(delta))/2;
    const fields=state.map((s,k)=>{
      const sites=s.fluid.map((v,i)=>clip(v/unit[k][i]));
      const local=board.bonds.map(([a,b])=>(sites[a]+sites[b])/2);
      return cut.mean?local.fill(mean(local)):local;
    });
    const [strain,habit]=fields;
    const gains=strain.map((x,i)=>{
      const y=habit[i], m=cut.off?0:g.depth*gate;
      return [1+(cut.rigid?0:m*x),1+(cut.noWriteGain?0:m*(x+y)/2),
              1-(cut.noReadGain?0:m*y)];
    });
    return {gains,gate,strain:mean(strain),habit:mean(habit),first:gains[0],
            sensitivity:state.map((s,k)=>mean(caps[k].map(i=>s.gain[i])))};
  },settle(fast,familiar,dt,cut){
    if(cut.freeze)return;
    for(const [k,s] of state.entries()){
      const release=zeros();
      for(const i of caps[k]){
        const x=clip(mean(ends[i].map(j=>k?familiar[j]:Math.abs(fast[j]))));
        const prior=s.previous[i];
        // Learn persistence from the next observation of the same patch.
        if(!cut.fixed)s.gain[i]=2*clip((s.gain[i]+g.learning*prior*
          (x-s.gain[i]*prior)/(g.regularizer+prior*prior))/2);
        s.previous[i]=x;
        release[i]=clip(x*s.gain[i]);
      }
      s.fluid=spread(s.fluid,release);
      const hz=g.base_hz+g.detune_hz*mean(caps[k].map(i=>release[i]));
      s.phase=(s.phase+turn*dt*hz)%turn;
    }
  }};
}

export function develop(board,saved){
  if(saved&&!saved.glands)throw Error('missing gland checkpoint');
  const {glands:old,...base}=saved??{};
  const organ=glands(board,old);
  const core=aster(board,saved?base:undefined,organ);
  return {sense:core.sense,save:()=>({...core.save(),glands:structuredClone(organ.state)})};
}
