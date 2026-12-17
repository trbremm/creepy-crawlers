import {tissue} from '../volumes/voice.mjs';
import {develop} from '../volumes/cajal_inquiry.mjs';

// Each touch starts the specimen from rest. Sum first arrivals across the
// chosen sheet. Later echoes might reveal a break beyond the chosen tap.
function measure(mesh, world, tap) {
  const depth=tap+1;
  const removed=new Set(world.missing);
  const edges=mesh.edges.filter(([a,b,axial],k)=>
    !removed.has(k) && !(axial && Math.floor(a/25)===world.fault));
  const specimen={...mesh,edges,substeps:depth+1};
  const packet=tissue(specimen).save();
  packet.v.fill(world.gain/25,0,25);
  const wave=tissue(specimen,packet);
  wave.step({});
  const sheet=wave.save().x.slice(25*depth,25*(depth+1));
  return sheet.reduce((a,b)=>a+b,0)/mesh.axial**depth+world.noise[tap];
}

export function run({board, specimenMesh, saved, trials, teach=false, cut={}}) {
  if (teach && Object.keys(cut).length) throw Error('controls are exam only');
  const pupil=develop(board,saved);
  const rows=[], examples=[];
  for (const w of trials) {
    const a=pupil.decide(undefined,cut);
    const x=measure(specimenMesh,w,a);
    const b=pupil.decide(x,cut);
    const y=measure(specimenMesh,w,b);
    const report=pupil.decide(y,cut);
    const reward=teach ? (report===w.fault ? 1 : -1) : 0;
    const trace=pupil.finish(reward);
    rows.push([w.fault,a,x,b,y,report,reward]);
    if (examples.length<4) examples.push(trace);
  }
  return {state:pupil.save(),rows,examples};
}
