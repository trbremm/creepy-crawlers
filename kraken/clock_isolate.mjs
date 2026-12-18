// Constant receptors, no body, no lateral links or exploration.
import {readFileSync,writeFileSync} from 'node:fs';
import mendel from '../mendel/kraken_rhythm.cjs';
import {Clock} from '../volumes/kraken_clock.mjs';
const json=name=>JSON.parse(readFileSync('kraken/results/rhythm-v1/'+name+'.json'));
const zeros=()=>Array(8).fill(0);
const joint=zeros().map(zeros);
const s={angle:joint,touch:joint,speed:joint,eye:zeros(),pressure:zeros(),shadow:zeros(),
  turn:0,hunger:.45,depletion:.14,effort:0,curiosity:.55};
const modes={fine10:{q:4,stretch:2},fine20:{q:4},fine40:{q:4,stretch:8},fine50:{q:4,stretch:10},normal:{},oddSelf:{stretch:5},slowSelf:{stretch:4},slowAll:{stretch:4,allLong:true},
  fastSelf:{self:true},fastAll:{ticks:true},zero:{}};
for(const [id,seed] of [11,29,47].entries()){
  const {nodes,plasticity}=mendel.read({...json('genome'),seed});
  const weights=json('live'+id).weights;
  for(const [name,config] of Object.entries(modes)){
    const b=new Clock(nodes,plasticity,{q:2,cut:true,...config});
    b.cut.readOnly=true;
    if(name!=='zero')b.lobes.forEach((l,i)=>l.rhythm.forEach((r,j)=>r.weights=weights[32*i+j].slice()));
    const tape=new Float64Array(400*b.q*256);
    for(let i=0;i<800;i++){
      b.step(s);
      if(i>=400)b.frames.forEach((f,t)=>f.forEach((v,j)=>tape.set(v,((i-400)*b.q+t)*256+32*j)));
    }
    writeFileSync(process.argv[2]+'/'+name+id+'.bin',new Uint8Array(tape.buffer));
  }
}
