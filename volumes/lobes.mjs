// Float64 implementation of volumes/material.py for the fixed 20 ms octet assay.
// No arena state, sensor labels, clock or behavioural decisions.
export function tissueFactory(board) {
  const {geometry:g, material:p, part:{weights:w,alpha}, bonds} = board;
  const n=w.n, origin=Float64Array.from(g.xyz.flat()), cells=[], fields=[];
  for(let i=0;i<n;i++) (w.isf[i]?fields:cells).push(i);
  const base=new Float64Array(n*n), degree=new Uint16Array(n);
  w.W.i.forEach((i,k)=>base[i*n+w.W.j[k]]=w.W.w[k]);
  for(const [i,j] of bonds){degree[i]++;degree[j]++;}
  const exchange=p.diffusion/Math.max(...degree);
  function kernel(x,i,j){
    if(i===j)return 0;
    const dx=x[3*j]-x[3*i],dy=x[3*j+1]-x[3*i+1],dz=x[3*j+2]-x[3*i+2];
    const d=Math.sqrt(dx*dx+dy*dy+dz*dz+1e-9);
    if(d>=g.reach)return 0;
    const win=1-(d/g.reach)**2;
    let b=0,a=0;
    for(let k=0;k<g.centres.length;k++){
      const r=win*win*Math.exp(-(((d-g.centres[k])/g.width)**2));
      b+=r*g.B[i][k];a+=r*g.G[i][k];
    }
    return (b+a*dz/d)/g.density[j];
  }
  const initial=new Float64Array(n*n);
  for(const i of cells)for(let j=0;j<n;j++){
    initial[i*n+j]=kernel(origin,i,j);
    if(Math.abs(initial[i*n+j]-base[i*n+j])>1e-5)throw Error('geometry mismatch');
  }
  return function create(saved){
    const x=saved?Float64Array.from(saved.x):origin.slice(), force=new Float64Array(3*n);
    const c=saved?Float64Array.from(saved.c):new Float64Array(n), change=new Float64Array(n);
    let old=saved?Float64Array.from(saved.old):new Float64Array(n), next=new Float64Array(n);
    function sample(input,probe,modes){
      for(const i of fields)next[i]=input[0]*w.fa[i][0]+input[1]*w.fa[i][1];
      if(probe)for(const i of fields)next[i]+=probe[0]*w.fb[i][0]+probe[1]*w.fb[i][1];
      if(modes){
        // Each existing feedback contact samples both spectra at its own angle.
        const {spectra,orders,scale,gain}=modes;
        const local=[];
        for(const i of fields){
          const [x,y]=w.fb[i];
          if(!x&&!y)continue;
          const theta=Math.atan2(y,x);
          let s=0;
          const incident=modes.loads?[0,0]:null;
          for(const [j,side] of spectra.entries())for(let k=0;k<orders.length;k++){
            const [a,b]=side[k],phase=orders[k]*theta;
            const wave=(a*Math.cos(phase)+b*Math.sin(phase))/2;
            s+=wave;
            if(incident)incident[j]+=wave;
          }
          if(incident){
            // Split the shared saturation along the two incident amplitudes.
            // Removing either wave leaves zero interaction on both faces.
            const total=incident[0]+incident[1];
            const slope=total===0?1:scale*Math.tanh(total/scale)/total;
            const pair=incident.map(v=>v*slope-scale*Math.tanh(v/scale));
            if(!incident[0]||!incident[1])pair.fill(0);
            modes.loads.push({x,y,pair});
          }
          local.push([i,x,y,gain*scale*Math.tanh(s/scale)]);
        }
        if(modes.project){
          // Matched sampling control. Retain only the first spatial mode.
          const u=2*local.reduce((sum,[,x,,s])=>sum+x*s,0)/local.length;
          const v=2*local.reduce((sum,[,,y,s])=>sum+y*s,0)/local.length;
          for(const [i,x,y] of local)next[i]+=x*u+y*v;
        }else for(const [i,,,s] of local)next[i]+=s;
      }
      let u=0,v=0;
      for(const i of cells){
        let drive=0;
        for(let j=0;j<n;j++){
          const k=i*n+j;
          drive+=(base[k]+(kernel(x,i,j)-initial[k]))*old[j];
        }
        next[i]=(1-alpha)*old[i]+alpha*Math.tanh(w.A[i]*old[i]+drive+w.base[i]);
        if(w.sl[i]===1){u+=next[i]*w.rd[i][0];v+=next[i]*w.rd[i][1];}
      }
      [old,next]=[next,old];
      for(let i=0;i<n;i++)change[i]=-p.clearance*c[i];
      exchangeField(bonds,exchange,c,change);
      for(const i of fields)change[i]+=12*Math.min(1,Math.max(0,old[i]))*(1-c[i]);
      for(let i=0;i<n;i++){
        c[i]+=.02*change[i];
        if(!(c[i]>=0&&c[i]<=1))throw Error('unstable transmitter');
      }
      for(let i=0;i<x.length;i++)force[i]=3*(origin[i]-x[i]);
      for(const [i,j,rest] of bonds){
        const a=3*i,b=3*j,dx=x[a]-x[b],dy=x[a+1]-x[b+1],dz=x[a+2]-x[b+2];
        const d=Math.sqrt(dx*dx+dy*dy+dz*dz);
        if(!(d>.25*rest))throw Error('unstable spring');
        const factor=2*(1-rest*(1-p.contraction*(c[i]+c[j])/2)/d);
        for(let k=0;k<3;k++){
          const pull=factor*(x[a+k]-x[b+k]);
          force[a+k]-=pull;force[b+k]+=pull;
        }
      }
      for(const i of cells)for(let k=3*i;k<3*i+3;k++)x[k]+=.02*force[k];
      return [u,v];
    }
    return {sample,save:()=>({x:[...x],c:[...c],old:[...old]})};
  };
}

export function brain(factory,size,saved){
  const tissue=Array.from({length:size},(_,i)=>factory(saved?.states[i]));
  let outputs=saved?.outputs??tissue.map(()=>[0,0]);
  return {
    step(inputs){
      outputs=tissue.map((t,i)=>t.sample(i===0?inputs[0]:i===16&&inputs.length===2?inputs[1]:outputs[i-1]));
      return inputs.length===1?[outputs.at(-1)]:[outputs[15],outputs[31]];
    },
    save:()=>({outputs,states:tissue.map(t=>t.save())})
  };
}

export function exchangeField(bonds,exchange,c,change){
  for(const [i,j] of bonds){
    const flux=exchange*(c[j]-c[i]);
    change[i]+=flux;change[j]-=flux;
  }
}
