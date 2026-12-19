import {tissue} from './voice.mjs';

// One geometry throughout. A reflected pair enters at z=0 and z=6.
// The middle sees the common mode. The two neighbours retain opposite motion.
export function relay(g,sites,saved,cut={}){
  const mesh={...g.bridge,ports:[]};
  if(cut.split)mesh.edges=mesh.edges.filter(([a,b,z])=>
    !z||![2,3].includes(Math.floor(Math.min(a,b)/25)));
  let field=tissue(mesh,saved);
  const face=z=>sites.map(i=>i+25*z);
  function step(input){
    if(cut.reset)field=tissue(mesh);
    if(cut.still)field.clearMotion();
    input.forEach((row,i)=>face(6*i).forEach((site,k)=>field.excite(site,row[k])));
    field.step({}, {freeze:cut.elastic});
    const near=[2,4].map(z=>field.displacement(face(z)));
    const common=field.displacement(face(3));
    const difference=near[0].map((x,i)=>(x-near[1][i])/2);
    return {near,common,difference};
  }
  // Read signed displacements after a tick. This tap never excites the mesh.
  const indices=Array.from({length:mesh.shape.reduce((a,b)=>a*b)},(_,i)=>i);
  return {step,save:field.save,inspect:()=>field.displacement(indices)};
}

export function cord(g,saved,cut={}){
  const c=g.cord;
  const names=['choice','motor','sense'];
  const [upper,down,up]=names.map(k=>relay(g,c[k],saved?.[k],cut));
  const s=structuredClone(saved?.local??{
    back:[[0,0,0],[0,0,0]],predict:[0,1].map(()=>c.sense.map(()=>[0,0])),
    previous:[[0,0],[0,0]]
  });
  function advance(commands,bids){
    const hand=commands.map(r=>[Math.cos(r.heading),Math.sin(r.heading)]
      .map(x=>x*r.speed/g.body.body.speed));
    const pressure=bids.map(d=>{
      const mean=(d[0]+d[1]+d[2])/3;
      return d.map(x=>Math.tanh(12*(x-mean)));
    });
    const a=upper.step(pressure);
    const b=down.step(hand);
    const errors=commands.map((r,j)=>{
      const sensed=r.mind.chorus;
      const [x,y]=s.previous[j];
      return sensed.delta.map((value,i)=>{
        if(!sensed.complete)return 0;
        const w=s.predict[j][i];
        const error=Math.tanh(value/(i<3?.25:20))-x*w[0]-y*w[1];
        if(!cut.freeze){
          w[0]+=c.learn*x*error;
          w[1]+=c.learn*y*error;
        }
        return error;
      });
    });
    // Outbound wave supplies the local efference copy for the next sample.
    s.previous=b.near.map(row=>row.map(q=>Math.tanh(q*4)));
    // Keep the measurements and total conductance per channel unchanged.
    // Only the two projections into the ascending sheet are reweighted.
    const sensed=errors.map((row,j)=>row.map((v,i)=>cut.offset?
      v*c.contacts[cut.reverse?1-j:j][i]:v));
    // Independent delay intervention. One extra sensory sample on
    // alternate bundles, with unit contact strength in both directions.
    const arriving=cut.lag?sensed.map((row,j)=>row.map((v,i)=>
      ((i<3?0:1)===(cut.reverse?1-j:j))?v:(s.history?.[j][i]??0))):sensed;
    if(cut.lag)s.history=sensed;
    const d=up.step(arriving);
    s.back=a.near.map((row,j)=>row.map((q,i)=>{
      const afferent=d.near[j][i]-d.near[j][5-i];
      const efferent=b.near[j][i%2]-b.near[j][1-i%2];
      return c.return_gain*Math.tanh(3*(q+(cut.noUp?0:afferent)+(cut.noDown?0:efferent)));
    }));
    return {common:Math.hypot(...b.common),opposed:Math.hypot(...b.difference),
            error:Math.hypot(...errors.flat())};
  }
  return {advance,inspect:()=>[up,upper,down].map(r=>r.inspect()),read:i=>cut.silent?undefined:s.back[i],
          save:()=>({local:structuredClone(s),choice:upper.save(),motor:down.save(),sense:up.save()})};
}
