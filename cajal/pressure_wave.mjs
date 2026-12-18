// Freeze the first sender and original taste history. Let only the walls respond.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {chamber} from '../docs/kraken/pressure.js';
import mendel from '../mendel/kraken_routes.cjs';
const folder=process.argv[2];
const read=file=>JSON.parse(readFileSync(folder+'/'+file+'.json'));
const g=mendel.read(read('genome')).plasticity.pressureOrgan;
const output=[];
for(let id=0;id<3;id++){
  const {trace}=read('body'+id).rows[0];
  const errors=trace.flatMap(row=>row.error.map(Math.abs));
  const index=errors.indexOf(Math.max(...errors)),t=Math.floor(index/8),origin=index%8;
  function play(remove,connected){
    const wall=Array.from({length:8},()=>({})),base=wall.map(()=>0);
    let prior=base.slice();
    return trace.map((row,k)=>{
      const next=row.inputs.map(([a,b],i)=>{
        const miss=k?trace[k-1].error[i]:0;
        const near=connected?(prior[(i+7)%8]+prior[(i+1)%8])/2:0;
        const loss=remove&&k===t+1&&i===origin?0:miss;
        const input=g.scale*Math.tanh(g.taste*loss+g.spread*near);
        const gauge=chamber(wall[i],g,a,input);
        if(connected&&!remove){
          assert.equal(input,b);
          assert.equal(gauge,row.gauge[i]);
        }
        base[i]+=g.adapt*(gauge-base[i]);
        return Math.tanh(gauge-base[i]);
      });
      prior=next;
      return next;
    });
  }
  for(const connected of [true,false]){
    const full=play(false,connected),removed=play(true,connected);
    const delta=full.map((r,k)=>r.map((v,i)=>v-removed[k][i]));
    const arrival=full[0].map((_,i)=>delta.findIndex(r=>Math.abs(r[i])>1e-10));
    for(let i=0;i<8;i++){
      const d=Math.abs(i-origin);
      assert.equal(arrival[i],connected||!d?t+1+Math.min(d,8-d):-1);
    }
    const peak=full[0].map((_,i)=>Math.max(...delta.map(r=>Math.abs(r[i]))));
    output.push({id,t,origin,connected,arrival,peak,delta:delta.slice(t,t+36)});
    console.log(id,connected,t,origin,arrival.join(','),peak[(origin+4)%8]);
  }
}
writeFileSync(folder+'/wave.json',JSON.stringify(output)+'\n');
