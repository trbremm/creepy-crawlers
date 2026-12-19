import {tissue} from './voice.mjs';

// Sparse 32-cubed coincidence field. Each coordinate is excited by one
// successive roll. Only cells hit by a completed triple carry pressure.
// The following roll supplies local delayed credit. No future samples,
// environment identifiers or block boundaries are visible to the reader.
export function returns(g,saved,cut={}){
  const s=structuredClone(saved??{sites:{},recent:[],pending:null,lessons:0});
  const field=tissue(g.mesh);
  function pores(y){
    const row=[];
    for(let i=0;i<g.size;i++){
      const x=Math.exp(-.5*((y-i*g.pitch)/g.width)**2);
      if(x>g.threshold)row.push([i,x]);
    }
    return row;
  }
  function observe(y){
    if(!Number.isFinite(y)||y<0)throw Error('Missing completed roll');
    const [last,older]=s.recent;
    if(s.pending&&!cut.freeze){
      const a=(older-y)**2,b=(last-y)**2;
      const credit=(a-b)/(a+b+g.regularizer);
      for(const [id,p] of s.pending){
        const c=s.sites[id]??=[0,0,0];
        // Fit the correction to the most recent change by local
        // least squares. Only a later roll can supply the numerator.
        if(g.relative){
          const d=older-last;
          c[0]+=p*d*d;
          c[1]+=p*d*(y-last);
          c[2]+=p*d*d*credit;
          continue;
        }
        c[0]=g.leak*c[0]+p;
        c[1]=g.leak*c[1]+p*(g.residual?y-last:y);
        c[2]=g.leak*c[2]+p*credit;
      }
      s.lessons++;
    }
    s.recent=[y,...s.recent.slice(0,1)];
    s.pending=null;
    let mass=g.prior??1,value=g.residual?0:y,utility=0;
    if(older!==undefined){
      const past=cut.erase?last:older;
      const [now,mid,old]=(g.relative?
        [Math.abs(y-last),Math.abs(last-past),Math.abs(y-past)]:
        [y,last,past]).map(pores);
      s.pending=[];
      for(const [i,x] of now)for(const [j,z] of mid)for(const [k,v] of old){
        const id=(i*g.size+j)*g.size+k;
        const p=x*z*v;
        s.pending.push([id,p]);
        const site=s.sites[id];
        if(!site||cut.vent)continue;
        mass+=p*site[0];value+=p*site[1];utility+=p*site[2];
      }
    }
    // Read the three pressures through identical axial paths.
    const [m,f,u]=field.pulse([0,4,24],[1,value/mass,utility/mass],[25,29,49]);
    const correction=g.relative?(last??y)-y:1;
    return {forecast:(g.residual?y:0)+correction*f/m,credit:u/m};
  }
  function gap(){s.recent=[];s.pending=null;}
  return {observe,gap,save:()=>structuredClone(s)};
}
