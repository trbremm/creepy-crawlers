// Same Genesis family wave and five-tick member path as the recruitment study.
import {grow} from './lesson_growth.mjs';
import {tissue} from './voice.mjs';

export function develop({mesh,body},saved,arm='recruit'){
  const memory=grow(mesh,arm,structuredClone(saved?.memory));
  const rhythm=tissue({...mesh.ordinary,substeps:body.substeps},saved?.rhythm);
  const proprio=tissue({...mesh.ordinary,substeps:5});
  const muscles=tissue({...mesh.ordinary,substeps:3});
  let previous=null;
  function observe(light,v,learn){
    if(previous===null||!learn)return;
    // Positive light change gates coincidence with the two velocity receptors.
    // No target, world coordinates, identity table or desired action.
    const [l,r]=proprio.pulse([0,4],[-v,v],[100,104]);
    if(light>previous&&Math.max(l,r)>0)memory.reveal([+(l>0),+(r>0)]);
  }
  function sense({cue,onset,light,v},learn=true){
    if(onset)previous=null;
    observe(light,v,learn);
    previous=light;
    const out=memory.predict({cue,start:0,direction:1},cue);
    const [left,right]=out.loads;
    const mass=left+right;
    const tremor=rhythm.step(onset?{message:[1]}:{})[0]*body.gain;
    const [a,b]=muscles.pulse([100,124],
      [mass?body.recall*left/mass:0,(mass?body.recall*right/mass:0)+tremor],[150,174]);
    const drive=body.drive*Math.tanh((b-a)/(mesh.ordinary.axial**2*mesh.ordinary.damping));
    return {drive,ask:onset&&!out.wave.some(x=>x>0)?cue:null,
      response:Math.sign(right-left),activation:out.wave.indexOf(Math.max(...out.wave))};
  }
  return {sense,save:()=>({memory:memory.save(),rhythm:rhythm.save()})};
}
