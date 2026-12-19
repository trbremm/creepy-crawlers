import {tissue} from './voice.mjs';

// Each address retains two independent pairs of competing forecasts.
// Only a completed visit to this address can settle either comparison.
export function blank(){
  const contact=()=>({weight:0,pair:null,returns:0});
  return {wake:contact(),sleep:contact()};
}

export function remember(contact,prior,candidate){
  contact.pair=[prior.slice(),candidate.slice()];
}

export function settle(g,credit,achieved){
  for(const c of [credit.wake,credit.sleep]){
    if(!c.pair)continue;
    const [old,next]=c.pair.map(row=>row.reduce((s,v,i)=>s+(v-achieved[i])**2,0));
    const advantage=(old-next)/(old+next+g.regularizer);
    c.weight+=g.rate*(advantage-c.weight);
    c.returns++;
    c.pair=null;
  }
}

// Independent copies of the Voice sheet. The trained inlet conductances
// share the same 4x4 layout as the memory addresses. A zero load has
// exactly the original learning rate and replay amplitude.
export function apertures(n,cells,key){
  const g=n.priority,mesh=tissue(g.mesh);
  const x=mesh.pulse(n.ports,cells.map(c=>c.credit[key].weight),n.ports.map(i=>i+25));
  return x.map(v=>1+g.depth*Math.tanh(g.sensitivity*v));
}
