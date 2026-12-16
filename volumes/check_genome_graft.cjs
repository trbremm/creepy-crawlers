/* node volumes/check_genome_graft.cjs [ear reader writer world]
   Freeze the body and writers. Exchange only the courier's memoized port. */
'use strict';
const assert=require('node:assert/strict');
const {isDeepStrictEqual:same}=require('node:util');
const {T,fields,signal}=require('./genome_colonies.cjs');
const {colony,splice,Port}=require('./genome_transcripts.cjs');
const {live,scenes,masks,table}=require('./genome_couriers.cjs');
const readers=require('./results/genome_transcripts.json').lines;
const frozen=require('./results/genome_couriers.json');
const worlds=scenes(870087,32);
assert.deepEqual(masks,frozen.masks);
assert.deepEqual(table,frozen.table);
function decode(traces,locus){
  return masks.map(mask=>traces.map(trace=>{
    const port=new Port();
    port.install(splice(locus,mask),T);
    let y;
    for(let i=0;i<T;i++)y=port.step(i,i,trace[i]);
    port.expire(T);
    assert.equal(port.program,null);
    return y;
  }));
}
function run(g,w,direct=false){
  const trace=[];
  const meals=live(g,w,{direct},trace);
  return {meals,trace};
}
const base=frozen.lines.map(l=>worlds.map(w=>run(l.g,w,true)));
const rows=[],pick=process.argv.slice(2).map(Number);
let example;
const original=table.slice();
try {
  for(const {seed:ear} of readers){
    const net=colony(ear);
    const traces=Array.from({length:4},(_,i)=>
      signal(net,[i&2?1:-1,i&1?1:-1],{points:fields,amp:[1,1]}));
    for(const {seed:reader,locus} of readers){
      const graft=decode(traces,locus);
      const signs=graft.flat().filter((y,i)=>y===original.flat()[i]).length;
      if(ear===29 && reader===29)assert.deepEqual(graft,original);
      table.splice(0,table.length,...graft);
      const row={ear,reader,signs,usedErrors:0,changed:0,better:0,worse:0,meals:0};
      frozen.lines.forEach(({seed,g},i)=>{
        let total=0;
        worlds.forEach((w,j)=>{
          const a=base[i][j],b=run(g,w);
          if(signs===24)assert.deepEqual(b,a);
          total+=b.meals;
          row.better+=Number(b.meals>a.meals);
          row.worse+=Number(b.meals<a.meals);
          for(const s of a.trace)for(const p of s.packets)if(p){
            const k=(p-1)%6,u=s.input[Math.floor((p-1)/6)];
            row.usedErrors+=Number(graft[k][u]!==original[k][u]);
          }
          const t=a.trace.findIndex((s,k)=>!same(s.v,b.trace[k].v));
          if(t>=0){
            row.changed++;
            const x=a.trace[t],y=b.trace[t];
            assert.deepEqual(x.input,y.input);
            assert.deepEqual(x.packets,y.packets);
            if(pick.length?same(pick,[ear,reader,seed,j]):!example&&reader===29){
              example={ear,reader,writer:seed,world:j,beat:t+1,input:x.input,packets:x.packets,
                native:x.action,graft:y.action,velocity:[x.v,y.v],meals:[a.meals,b.meals]};
            }
          }
        });
        row['writer'+seed]=total;
        row.meals+=total;
      });
      rows.push(row);
    }
  }
} finally { table.splice(0,table.length,...original); }
console.table(rows);
console.log(example??'No differing movement for this selection.');

// Reuse #76 scenes for diagnosis only. Both readers see the same trace.
const r=require('./genome_foragers.cjs').random(760076);
const {words}=require('./genome_colonies.cjs');
const varied=Array.from({length:128},()=>({
  points:fields.map(p=>p.map(x=>x+.32*r()-.16)),amp:[.5+r(),.5+r()]}));
for(const [ear,donor] of [[47,11],[11,47]]){
  const net=colony(ear);
  const traces=varied.flatMap(scene=>words.map(w=>signal(net,w,scene)));
  const errors=reader=>{
    const answers=decode(traces,readers.find(l=>l.seed===reader).locus);
    return traces.map((_,i)=>answers.flatMap((a,k)=>a[i]===original[k][i%4]?[]:[k]));
  };
  const local=errors(ear),foreign=errors(donor);
  const paired={bothPass:0,localOnly:0,foreignOnly:0,bothFail:0};
  let first;
  local.forEach((bad,i)=>{
    const other=foreign[i];
    paired[bad.length?(other.length?'bothFail':'foreignOnly'):(other.length?'localOnly':'bothPass')]++;
    if(!first&&Boolean(bad.length)!==Boolean(other.length)){
      first={scene:Math.floor(i/4),word:words[i%4],failedReader:bad.length?ear:donor,
        masks:(bad.length?bad:other).map(k=>masks[k])};
    }
  });
  console.log({ear,paired,first});
}
