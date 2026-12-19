import {step} from './pressure_only.mjs';

// The inlet sites have no incoming edges and are empty between reads.
// A new sample and the previous forecast coexist only inside this step.
export function forecast(sheet,lobe,signals){
  const p=lobe.surf??sheet.sites.map(()=>0);
  sheet.bank.forEach(({inlet},j)=>{
    inlet.forEach((at,k)=>p[at]=signals[j][k]);
  });
  lobe.surf=step(sheet,p,[]);
  return sheet.bank.map(({output})=>lobe.surf[output]);
}

export function signals(g,p,raw,touch,cut){
  const pulse=p[1]+raw*(1-Math.tanh(g.inhibition*p[0]));
  const graded=cut.flatSurf?touch:Math.min(2,pulse);
  const x=[touch,graded-(g.residual?touch:0)];
  if(g.pool)x.push(0,0);
  if(g.echo)g.echo.forEach((at,k)=>{
    const coincidence=p[at]+raw*p[g.delays[k]];
    const v=cut.flatSurf||cut.noEcho?0:coincidence;
    if(g.pool){
      x[2]+=g.pool.gain*v;
      const valve=cut.linearPool ? .5 : Math.tanh(g.pool.sensitivity*v);
      if(g.pool.balanced)x[3]+=v*(valve-(cut.linearPool ? .5 : Math.tanh(g.pool.sensitivity)));
      else x[3]+=g.pool.gain*v*valve;
    }else x.push(.5*v);
  });
  return x.map(v=>Math.min(2,v));
}

// One synchronous diffusion step. Each position trades only with its
// immediate angular neighbors at the same depth and offset.
export function propagate(sheet,lobes,cut){
  if(!sheet.exchange||cut.isolateSurf)return;
  const r=sheet.exchange;
  for(const {slow} of sheet.bank)for(const at of slow){
    const p=lobes.map(l=>l.surf[at]);
    for(let i=0;i<8;i++){
      const left=p[(i+7)%8],right=p[(i+1)%8];
      lobes[i].surf[at]+=r*(left+right-2*p[i]);
    }
  }
}
