// Each sector reports only the two port energies. One sample to the head,
// one back. The head never reads signed messages, target errors or actions.
export function regulate(lobes,g,cut){
  const h=lobes[0].regulator??={history:[],tick:0,episodes:0,remaining:0,rest:0,settings:null};
  const outgoing=h.settings;
  const width=g.cortex+g.tree+g.head+2;
  const report=[.01,.01];
  const reports=lobes.map(l=>{
    const power=[.01,.01];
    for(const f of l.questions?.frames??[])
      for(let k=0;k<f.length;k+=2){
        const port=+(f[k]>=width),value=f[k+1]**2;
        if(g.sectorWarning)power[port]+=value;
        else report[port]+=value/lobes.length;
      }
    return power;
  });
  if(g.sectorWarning){
    for(let k=0;k<2;k++)report[k]=reports.reduce((a,x)=>a+x[k]/lobes.length,0);
    report.push(...reports.flat());
  }
  h.history.push(report);
  if(h.history.length>48)h.history.shift();
  h.tick++;
  h.writing=false;
  if(h.tick>=96&&!cut.holdHead){
    const mean=[0,1].map(k=>h.history.reduce((a,x)=>a+x[k],0)/48);
    if(!h.settings)h.settings=mean;
    h.risk=0;
    for(let sector=g.sectorWarning?1:0;sector<report.length/2;sector++){
      let risk=0;
      for(let k=0;k<2;k++){
        const channel=2*sector+k;
        let peak=h.history.reduce((a,x)=>a+x[channel],0)/48;
        for(let m=1;m<=3;m++){
          let a=0,b=0;
          h.history.forEach((v,i)=>{
            const phase=Math.PI*m*i/24;
            a+=v[channel]*Math.cos(phase);b+=v[channel]*Math.sin(phase);
          });
          peak+=Math.hypot(a,b)/24;
        }
        risk+=g.rate*(peak-.01)/h.settings[k];
      }
      if(risk>h.risk){h.risk=risk;h.sector=sector}
    }
    if(!h.rest&&!h.remaining&&h.risk>=1.6){
      h.remaining=8;
      h.episodes++;
    }
    if(h.remaining){
      h.settings=mean;
      h.writing=true;
      if(!--h.remaining)h.rest=16;
    }else if(h.rest)h.rest--;
  }
  return outgoing;
}
