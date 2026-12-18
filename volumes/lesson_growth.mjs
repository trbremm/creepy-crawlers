// Experimental Genesis contact plasticity in a fixed, validated Voice mesh.
// No family table, task schedule or expected answers enter the volume.
import {develop} from "./genesis.mjs";
import {tissue} from "./voice.mjs";

export function grow(mesh,arm,saved){
  const family=develop(mesh,saved?.family);
  const g=mesh.ordinary;
  const direct=tissue({...g,substeps:5}), motor=tissue({...g,substeps:3});
  const face=Array.from({length:25},(_,i)=>100+i);
  const spare=arm==="spare";
  const fresh=()=>({w:[0,0],agreement:0});
  const contacts=saved?.contacts??(spare?Object.fromEntries(face.map(i=>[i,fresh()])):{});
  let pending;
  function predict(stimulus,address,cut=false){
    const base=family.predict(stimulus,{detail:true});
    const pulse=direct.pulse([address],[1],face,{split:cut});
    const active=face.filter((_,i)=>pulse[i]>0);
    if(active.length>1)throw Error("Ambiguous direct wave");
    const site=active[0];
    const branch=contacts[site];
    // Divisive normalization before convergence on the same pair of output sites.
    const total=base.loads[0]+base.loads[1];
    const drive=base.loads.map((x,k)=>(total?x/total:0)+(branch?.w[k]??0));
    const loads=motor.pulse([100,124],drive,[150,174]);
    pending={site,base:base.loads};
    return {pick:loads[0]===loads[1]?null:loads[0]>loads[1]?0:3,
            wave:base.wave,pulse,loads};
  }
  function reveal(retina){
    const {site,base}=pending;
    family.reveal(retina);
    pending=null;
    if(site===undefined||arm==="fixed")return;
    const echo=direct.pulse([0,4],retina,[100,104]);
    const sum=echo[0]+echo[1];
    const contrast=(base[0]-base[1])*(echo[0]-echo[1]);
    if(contrast<0)contacts[site]??=fresh();
    const c=contacts[site];
    if(!c)return;
    for(let k=0;k<2;k++)c.w[k]=.25*c.w[k]+.75*echo[k]/sum;
    c.agreement=contrast>0?c.agreement+1:0;
    if(!spare&&c.agreement>=2)delete contacts[site];
  }
  return {predict,reveal,save:()=>({family:family.save(),contacts})};
}
