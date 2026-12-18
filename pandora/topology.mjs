import {readFileSync} from 'node:fs';
import net from 'node:net';
import {grow} from '../volumes/topology.mjs';
globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error('offline')};
const {board,lessons,saved,worlds,arms,probes,variants}=JSON.parse(readFileSync(0,'utf8'));
const brain=grow(board,saved);
if(lessons) brain.school(lessons);
// Slot i points to a neighbouring node. Only a motor can change the viewpoint.
function walk({views,start,steps},arm){
  let node=start;
  const trace=[];
  for(let t=0;t<steps;t++){
    const mode=arm==='mixed'?['graph','text','cloud'][t%3]:
      ['bridge','feet','ear'].includes(arm)?'graph':arm;
    const contacts=views[mode][node];
    const action=brain.step(contacts.map(([slot,,x])=>[slot,x]),arm);
    const target=contacts.find(([slot])=>slot===action);
    const next=action===3?'stop':action===4?'fork':target?.[1]??'invalid';
    trace.push(next);
    if(typeof next!=='number') break;
    node=next;
  }
  return trace;
}
const results=Object.fromEntries(arms.map(a=>[a,worlds.map(w=>walk(w,a))]));
const interventions=variants?.map(state=>{
  const twin=grow(board,state);
  return probes.map(x=>twin.probe(x).action);
});
process.stdout.write(JSON.stringify({saved:brain.save(),results,probes:probes?.map(brain.probe),interventions}));
