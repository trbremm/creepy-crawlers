// Frozen probes, no observer or counterfactual enters the swimming animal.
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_glands.cjs';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {rates} from '../docs/kraken/forecast.js';
import load from '../docs/tentacle/mujoco.js';
const json=p=>JSON.parse(readFileSync(p));
const {nodes,plasticity:g}=mendel.read(json('kraken/results/glands-v1/genome.json'));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,g);
const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
const peak=x=>Math.max(...x.map(Math.abs));
const sources=[4,6],receiver=5,tip=7;
const receptor=c=>c.lobes[receiver].learn[tip];
function sample(s,source=-1,follow=false){
  const touch=s.touch.map(v=>v.slice());
  for(const i of sources)touch[i][tip]=Number(i===source);
  touch[receiver][tip]=Number(follow);
  return {...s,touch};
}
function clone(c){
  const b=new Cortex(nodes,g);
  b.lobes=structuredClone(c.lobes);
  return b;
}
const rows=[];
for(const [seed,angle] of [0,.117,-.331,.508,-.229,.731].entries()){
  sea.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],k)=>sea.place(k,[x*a-z*b,z*a+x*b]));
  const tape=[],background=[];
  for(let t=0;t<500;t++){
    sea.step();tape.push(sea.last);
  }
  // Different, later start times, with the three diagnostic touch bits silent.
  const neutral=new Cortex(nodes,g);
  for(let t=0;t<500;t++){
    if(t>=400&&t%6===4&&t<499)background.push({t,c:clone(neutral)});
    neutral.step(sample(tape[t]));
  }
  function train(source,kind,ratesTape){
    const c=new Cortex(nodes,g),schedule=[],path=[];
    for(let pair=0;pair<24;pair++){
      const target=pair<12?source:10-source;
      for(let j=0;j<16;j++){
        const t=16*pair+j;
        const cue=sources[(Math.floor(j/8)+pair+seed)%2];
        const follow=j%8===1&&(kind==='unpaired'?
          Math.floor(j/8)===seed%2:cue===target);
        schedule.push(rates(c.lobes,g));
        if(kind==='fixed')c.cut.rates=Array(8).fill(g.rate);
        if(kind==='shift')c.cut.rates=ratesTape[(t+352)%384];
        if(kind==='constant')c.cut.rates=ratesTape;
        if(kind==='off')c.cut.freeze=true;
        c.step(sample(tape[t],j%8===0?cue:-1,follow));
      }
      path.push(receptor(c).weights.slice(3));
    }
    return {path,schedule};
  }
  for(const src of sources){
    const trained=train(src,'glands');
    const fixed=trained.schedule[0].map((_,i)=>mean(trained.schedule.map(v=>v[i])));
    for(const kind of ['glands','fixed','constant','shift','off','unpaired']){
      const {path}=kind==='glands'?trained:train(src,kind,kind==='constant'?fixed:trained.schedule);
      const trials=[];
      for(const {t,c} of background){
        // Only the two incoming coefficients of one cell are transferred.
        function probe(cue,mode){
          const q=clone(c);q.cut.freeze=true;
          const p=receptor(q);
          const w=path[11].slice();
          if(mode==='swap')w.reverse();
          if(mode==='pool')w.fill(mean(w));
          p.weights.splice(3,2,...w);
          q.step(sample(tape[t],cue));
          const forecast=p.forecast;
          // Feed unperturbed outgoing rows at the join so only the trace
          // of the addressed change can distinguish equal tip events.
          if(mode!=='open'){
            const rest=clone(c);rest.cut.freeze=true;
            rest.step(sample(tape[t]));
            for(const i of sources)q.lobes[i].history[0]=rest.lobes[i].history[0];
          }
          const lateral=.09*sources.reduce((s,i)=>s+q.lobes[i].history[0][tip],0);
          const cmd=q.step(sample(tape[t+1]));
          return {forecast,lateral,cell:q.lobes[receiver].history[0][tip],arm:cmd.torque[receiver]};
        }
        const record={t};
        for(const mode of ['open','equal','pool','swap']){
          const x=probe(src,mode),y=probe(10-src,mode);
          const d={forecast:x.forecast-y.forecast,lateral:x.lateral-y.lateral,
            cell:x.cell-y.cell,torque:x.arm[7]-y.arm[7],
            loss:((1-x.forecast)**2+y.forecast**2)/2};
          if(mode!=='open')assert.equal(d.lateral,0);
          if(mode==='pool')assert(peak([d.forecast,d.cell,d.torque])<1e-12);
          if(mode==='swap')for(const k of ['forecast','cell','torque'])
            assert(Math.abs(d[k]+record.equal[k])<1e-12);
          record[mode]=d;
        }
        trials.push(record);
      }
      const result={angle,src,kind,path,trials};
      rows.push(result);
    }
  }
  console.log('placement',angle);
}
sea.close();
writeFileSync('kraken/results/river.json',JSON.stringify(rows)+'\n');
