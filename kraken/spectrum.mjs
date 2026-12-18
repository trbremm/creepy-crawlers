import {advance} from '../docs/kraken/routes.js';
import {writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const modes=Array.from({length:17},(_,j)=>j+1).filter(h=>h%5&&h%7);
function power(l){
  const w=l.channel.weights;
  return modes.map((_,j)=>(w[2*j]**2+w[2*j+1]**2)**4);
}
export function run({id,school,trial,folder,sea}){
  const languages=rectangles();
  const rows=[];
  for(const world of [1,-1]){
    const births=languages.map(gaps=>school(world,gaps));
    for(const [i,gaps] of languages.entries()){
      if(i%3!==id)continue;
      const born=births[i],powers=power(born.lobes[1]);
      const peak=modes[powers.indexOf(Math.max(...powers))];
      const donor=births[(i+1)%births.length];
      const controls={live:{},fixed:{fixed:3},equal:{equal:true},swap:{transplant:donor.lobes.map(power)}};
      // In darkness no channel can affect the body. Run the common 124
      // physical ticks once, then branch only the isolated pressure history.
      sea.restore(born);
      for(let t=0;t<124;t++)sea.step();
      const dark=sea.save();
      for(const delta of [0,-1,1,2])for(let bits=0;bits<8;bits++){
        const signs=[0,1,2].map(j=>(bits>>j)&1?1:-1);
        const onsets=[0];
        for(const [j,sign] of signs.entries()){
          onsets.push(40*j+gaps[sign===1?0:1]+(delta===2?((j+i)%2?2:-2):j===id?delta:0),40*(j+1));
        }
        const target=world*Math.sign(signs.reduce((x,y)=>x+y));
        const fork=structuredClone(dark);
        born.lobes.forEach((l,k)=>{
          const q=structuredClone(l.channel);
          for(let t=0;t<124;t++)advance(q,born.plasticity.routes,Number(onsets.includes(t)),0);
          fork.lobes[k].channel=q;
        });
        let before;
        for(const [name,cut] of Object.entries(controls)){
          const {before:pose,...r}=trial(null,0,{onsets:[],school:fork,lag:0,angle:1.14,r:1.53,audit:true,cut});
          if(!bits&&name==='live'){
            const original=trial(null,120,{onsets,school:born,lag:4,angle:1.14,r:1.53,audit:true,cut});
            assert.deepEqual(original,{before:pose,...r});
          }
          if(before)assert.deepEqual(before,pose);
          before=pose;
          rows.push({i,world,peak,delta,bits,target,name,...r});
        }
      }
      console.log(id,world,i,peak,...Object.keys(controls).map(name=>rows.filter(r=>r.world===world&&r.i===i&&r.name===name&&r.first===r.target&&r.held>=25).length));
    }
  }
  writeFileSync(folder+'/panel'+id+'.json',JSON.stringify({languages,rows})+'\n');
}

export function rectangles(){
  const languages=[];
  for(let a=1;a<18;a++)for(let b=a+1;b<18;b++)
    if([5,7].every(p=>(a-b)%p===0||(a+b)%p===0))languages.push([20-b,20-a,20+a,20+b]);
  assert.equal(languages.length,6);
  return languages;
}

export const stretch=(gap,rate)=>3+((gap-20)*rate+17+350)%35;
export function transfer({id,school,trial,folder,film}){
  const gaps=rectangles()[0],rate=id+1;
  const lessons=[-1,0,1].map(offset=>gaps.map(d=>stretch(d+offset,rate)));
  const smooth=modes.map(h=>((1+Math.cos(2*Math.PI*h/35))/2)**8);
  const rows=[];
  for(const world of [1,-1]){
    const born=school(world,gaps,lessons);
    const powers=power(born.lobes[1]),peak=modes[powers.indexOf(Math.max(...powers))];
    for(let bits=0;bits<8;bits++){
      const onsets=[0];
      let vote=0;
      for(let j=0;j<3;j++){
        const positive=bits&(1<<j);
        vote+=positive?1:-1;
        onsets.push(40*j+stretch(gaps[positive?0:1]+(j===1?-2:2),rate),40*(j+1));
      }
      const target=world*Math.sign(vote),pair=[];
      let before;
      for(const [name,cut] of Object.entries({live:{},equal:{equal:true},smooth:{gains:smooth}})){
        const {before:pose,...r}=trial(null,120,{onsets,school:born,lag:4,angle:1.14,r:1.53,audit:true,cut,film});
        if(before)assert.deepEqual(before,pose);
        before=pose;
        const row={world,peak,rate,bits,name,target,onsets,...r};
        rows.push(row);
        if(film)pair.push({...row,before});
      }
      if(film&&pair[0].first===target&&pair[0].held>=25&&pair[1].first===-target){
        writeFileSync(folder+'/film.json',JSON.stringify(pair.slice(0,2))+'\n');
        return;
      }
    }
    console.log(id,world,peak,...['live','equal','smooth'].map(name=>rows.filter(r=>r.world===world&&r.name===name&&r.first===r.target&&r.held>=25).length));
  }
  assert.ok(!film);
  writeFileSync(folder+'/transfer'+id+'.json',JSON.stringify(rows)+'\n');
}
