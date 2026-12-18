import {readFileSync} from 'node:fs';
import {tissue} from '../volumes/voice.mjs';
import {active,reader} from '../volumes/reafference.mjs';
const {board,seed,start,ticks,train=false,hits=[],passive=false,
       blocked=false,probe=null,feedback=true,save=false}=JSON.parse(readFileSync(0,'utf8'));
const {mesh,g,sites}=board;
const body=tissue({...mesh,ports:[]},start?.body);
const source=active(board,seed,start?.source);
const names=['long','full','sensory','cut','rotate','delay','naive'];
const ears=Object.fromEntries(names.map(name=>[name,
    reader(g,name==='long'?true:name==='sensory'?false:'short',start?.ears[name])]));
const events=Object.fromEntries(names.map(k=>[k,[]]));
const zero=Array(8).fill(0);
let prev=start?.prev??zero;
const moves=[],frames=[],inserted=[];
let j=0;
for(let t=0;t<ticks;t++){
  const sense=body.displacement(sites);
  const motor=passive?zero:source.step(feedback?sense:sense.map(()=>0));
  motor.forEach((v,k)=>{
    if(v){
      moves.push([t,k,v]);
      if(!blocked)body.excite(mesh.inputs[k],v);
      // The apparatus can deliver an additional tap after a motor fires.
      if(probe&&t+1<ticks){
        const site=(k+probe.offset)%8;
        inserted.push([t,site,probe.power]);
        body.excite(mesh.inputs[site],probe.power);
      }
    }
  });
  while(j<hits.length&&hits[j][0]===t){
    const [,k,p]=hits[j++];
    body.excite(mesh.inputs[k],p);
  }
  body.step({});
  const x=body.displacement(sites);
  frames.push(x);
  for(const name of names){
    let signal=motor;
    if(!train){
      if(name==='cut')signal=zero;
      if(name==='rotate')signal=motor.slice(1).concat(motor[0]);
      if(name==='delay')signal=prev;
    }
    const r=ears[name].step(x,signal,train&&name!=='naive');
    for(const k of r.events)events[name].push([t,k]);
  }
  prev=motor;
}
if(j!==hits.length)throw Error('unused stimulus');
const end=save?{body:body.save(),source:source.save(),prev,
  ears:Object.fromEntries(names.map(n=>[n,ears[n].save()]))}:undefined;
console.log(JSON.stringify({end,moves,frames,events,inserted}));
