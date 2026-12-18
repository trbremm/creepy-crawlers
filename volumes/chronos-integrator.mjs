import {glands} from './aster_glands.mjs';

// Two planes of four opposed planar receptors. Accumulate signed delta-v
// in the local body axes. The two Aster caps see only incident bonds.
export function integrator(g,saved,cut={}){
  const xyz=g.geometry.xyz, caps=glands(g,saved?.caps);
  let v=saved?.v?.slice()??xyz.map(()=>0);
  if(saved&&(!saved.caps||!saved.v||v.length!==xyz.length||!v.every(Number.isFinite)))
    throw Error('Bad integrator state');
  const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
  const ends=xyz.map((_,i)=>g.bonds.flatMap(([a,b],k)=>a===i||b===i?[k]:[]));
  function step({accelerometer:a,attitude:r},dt,turn=0){
    const valid=dt>0&&dt<=g.gap&&[a?.x,a?.y,a?.z,r?.pitch,r?.roll].every(Number.isFinite);
    const p=valid?r.pitch*Math.PI/180:0,b=valid?r.roll*Math.PI/180:0;
    // Approximate gravity rejection, assuming an upright body. No locator
    // or speed derivative enters this receptor. No invented impulse in gaps.
    const forward=valid?-(a.y*Math.cos(p)+(a.z*Math.cos(b)+a.x*Math.sin(b))*Math.sin(p)):0;
    const left=valid?a.x*Math.cos(b)-a.z*Math.sin(b):0;
    const dv=xyz.map(([x,y])=>9.80665*dt*(x*forward+y*left));
    // Transport the old planar vector into the newly turned body axes.
    // Positive rotation is defined toward body left. Preserve other modes.
    if(valid&&turn){
      const [f,l]=[0,1].map(k=>mean(xyz.map((pt,i)=>pt[k]*v[i])));
      const c=Math.cos(turn),s=Math.sin(turn);
      v=v.map((u,i)=>u+xyz[i][0]*((c-1)*f+s*l)+xyz[i][1]*((c-1)*l-s*f));
    }
    const prior=caps.read({...cut,steady:true});
    const gain=ends.map(ids=>cut.constant??mean(ids.map(k=>prior.gains[k][1])));
    const flux=v.map(()=>0);
    for(const [i,j] of g.bonds){
      const d=(v[j]-v[i])*g.exchange*dt;
      flux[i]+=d;flux[j]-=d;
    }
    const old=v;
    v=valid?v.map((u,i)=>(u+flux[i])*Math.exp(-dt/g.tau)+gain[i]*dv[i]):v.map(()=>0);
    const strain=g.bonds.map(([i,j])=>(dv[i]-dv[j])/(2*g.scale));
    const stored=g.bonds.map(([i,j])=>Math.abs(old[i]-old[j])/(2*g.scale));
    if(dt>0)caps.settle(strain,stored,dt,cut);
    const [axial,lateral]=[0,1].map(k=>mean(xyz.map((pt,i)=>pt[k]*v[i])));
    // Only the reuse contact gets this continuous input. The original
    // field still competes for ask/reuse/wait, without a motor override.
    const doubt=cut.unplug?0:g.depth*Math.tanh(Math.max(0,-axial)/g.scale);
    return {axial,lateral,doubt,gain:mean(gain),valid};
  }
  return {step,save:()=>({v:v.slice(),caps:structuredClone(caps.state)})};
}
