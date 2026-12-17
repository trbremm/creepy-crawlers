import {readFileSync} from 'node:fs';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
const json = file=>JSON.parse(readFileSync(new URL('../docs/'+file+'.json',import.meta.url)));
const nodes=json('kraken/birth').nodes;
const sea=new Sea(await load(),json('tentacle/tent').xml[8],nodes);
const trials={},samples=[],states=[];
// Keep the first four seconds identical. Intervene before tick 201.
// 'noAdapt' zeros the curiosity input (also a direct port), not a pure
// removal of memory. 'noLinks' keeps local hold and lateral connections.
const modes=['live','fixed','off','noLinks','noEffort','noSpeed','noJet','turn','angle','eye','touch','depletion','proprio','internal','onlyTurn','onlyAngle','onlySpeed','onlyProprio','noAdapt',
 'zeroTurn','halfTurn','doubleTurn','slowLink','cutLink','cutReverse','cutSide','cutReturn','control','restore'];
for(const mode of (process.argv.length>2 ? process.argv.slice(2) : modes)){
  sea.reset();
  const rows=trials[mode]=[];
  for(let t=0;t<800;t++){
    if(mode==='live' && t>=200 && t<228){samples.push(sea.sense());states.push(structuredClone(sea.brain.lobes));}
    if(t===200){
      const fixed=sea.sense(), brain=sea.brain, step=brain.step.bind(brain);
      if(mode==='noLinks')brain.nodes=nodes.map(c=>({...c,inputs:[]}));
      // Probe the short signed loops around the body-turn receptor.
      const edges={slowLink:[25,28],cutLink:[25,28],cutReverse:[28,4],cutSide:[25,9],cutReturn:[4,25],control:[7,5],restore:[25,28]};
      if(edges[mode]){
        const [from,to]=edges[mode];
        brain.nodes=structuredClone(nodes);
        const dst=brain.nodes[to];
        if(mode==='slowLink')dst.inputs.find(e=>e.from===from).delay=3;
        else dst.inputs=dst.inputs.filter(e=>e.from!==from);
      }
      brain.step=s=>{
        if(mode==='zeroTurn')s.turn=0;
        if(mode==='halfTurn')s.turn*=.5;
        if(mode==='doubleTurn')s.turn*=2;

        for(const key of Object.keys(s)){
          const proprio=['turn','speed','angle'].includes(key);
          if(mode===key || (mode==='proprio' && proprio) ||
             (mode==='internal' && ['effort','depletion','hunger'].includes(key)) ||
             (mode.startsWith('only') && !(mode==='onlyProprio'?proprio:key===mode.slice(4).toLowerCase())))s[key]=fixed[key];
        }
        if(mode==='noAdapt') s.curiosity=0;
        if(mode==='noEffort')s.effort=fixed.effort;
        if(mode==='noSpeed')s.speed=fixed.speed;
        const c=step(mode==='fixed'?fixed:s);
        if(mode==='noJet')c.jet=0;
        return c;
      };
    }
    if(mode==='restore' && t===400)sea.brain.nodes=nodes;
    sea.step(t>=200 && mode==='off');
    const [x,y]=sea.center;
    const reach=sea.arms.map(a=>Math.hypot(a[8][0]-x,a[8][1]-y));
    const avg=a=>a.reduce((x,y)=>x+y,0)/a.length;
    rows.push([sea.cmd?.jet||0,sea.effort,avg(reach),Math.hypot(...sea.d.qvel.slice(0,2)),
      avg(sea.cmd?.torque.flat()||[0]),avg(sea.cmd?.suck.flat()||[0]),sea.brain.lobes[0].history[0][25],sea.brain.lobes[0].history[0][27]]);
  }
}
sea.close();
// Swap the stored state and the constant signal at two phases. No body
// is advanced here. Use the same fixed input on every tick of a run.
function isolated(sample,i,net=nodes){
  const brain=new Cortex(net);
  brain.lobes=structuredClone(states[i]);
  return Array.from({length:600},()=>brain.step(sample).jet).slice(200);
}
if(samples.length){
  trials.freeze=samples.map((sample,i)=>isolated(sample,i));
  trials.swap={};
  for(const i of [0,16])for(const j of [0,16]){
    const s=samples[j], other=samples[16-j];
    const variants={original:s,swapTurn:{...s,turn:other.turn},zeroTurn:{...s,turn:0}};
    for(const [name,input] of Object.entries(variants))
      trials.swap[i+'_'+j+'_'+name]=isolated(input,i);
  }
  for(const [from,to] of [[25,28],[28,4],[4,25],[25,9]]){
    const net=structuredClone(nodes);
    net[to].inputs=net[to].inputs.filter(e=>e.from!==from);
    trials.swap['cut_'+from+'_'+to]=isolated(samples[16],16,net);
  }
  trials.turnSamples=samples.map(s=>s.turn);
}
console.log(JSON.stringify(trials));
