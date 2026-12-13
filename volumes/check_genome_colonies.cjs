/* node volumes/check_genome_colonies.cjs [new-report.json] */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {random}=require('./genome_foragers.cjs');
const {develop,signal,words,fields,quantize,grade,T}=require('./genome_colonies.cjs');
const frozen=require('./results/genome_colonies.json');
const r=random(720072);
const scenes=Array.from({length:128},()=>({points:fields.map(p=>p.map(x=>x+.32*r()-.16)),amp:[.5+r(),.5+r()]}));
const minus=(p,q)=>p.map((x,i)=>x-q[i]);
function volume(net,q){
  const [a,...rest]=q.ids.map(i=>net.nodes[i].p);
  const vectors=rest.map(p=>minus(p,a));
  let v=0;
  for(const [x,y,z] of vectors)for(const [i,j,k] of vectors)for(const [u,w,h] of vectors)
    v=Math.max(v,Math.abs(x*(j*h-k*w)+y*(k*u-i*h)+z*(i*w-j*u))/6);
  return v;
}
function audit(src,dst,shift){
  const ids=new Map(src.map((a,i)=>[a.id,dst[i].id]));
  assert.equal(src.length,dst.length);
  for(const [i,a] of src.entries()){
    const b=dst[i];
    assert.notEqual(a,b);assert.notEqual(a.p,b.p);assert.notEqual(a.inputs,b.inputs);
    assert.deepEqual(minus(b.p,a.p).map((x,k)=>Math.abs(x-shift[k])<1e-12),[true,true,true]);
    for(const k of ['age','children','phase'])assert.equal(a[k],b[k]);
    const edges=a.inputs.filter(e=>ids.has(e.from));
    assert.deepEqual(b.inputs,edges.map(e=>({...e,from:ids.get(e.from)})));
    edges.forEach((e,j)=>assert.notEqual(b.inputs[j],e));
  }
}
// Empirical oracle: majority word per code, evaluated on those same rows.
function distinguish(rows,key){
  const counts=new Map();
  for(const a of rows){
    const s=key(a.z);
    if(!counts.has(s))counts.set(s,[0,0,0,0]);
    counts.get(s)[a.word]++;
  }
  let correct=0,entropy=0;
  for(const bins of counts.values()){
    const n=bins.reduce((a,b)=>a+b);
    correct+=Math.max(...bins);
    for(const c of bins)if(c)entropy-=c/rows.length*Math.log2(c/n);
  }
  return {correct,patterns:counts.size,bits:2-entropy};
}
function test(line){
  const {best,seed,noCopy}=line,g=best.g;
  assert.deepEqual(grade(g,noCopy),best);
  const net=develop(g,{noCopy,audit}),untagged=develop(g,{noCopy,unmarked:true});
  const plain=develop(g,{noCopy:true}),volumes=net.groups.map(q=>volume(net,q));
  assert(volumes.every(v=>v>1e-6));
  const tests={},rows=[],traces=[];
  const classify=z=>best.read.map(o=>o.sign*z[o.t]);
  function score(name,z,w){
    const y=classify(z),t=tests[name]??={a:0,b:0,both:0};
    t.a+=Number(w[0]===y[0]);t.b+=Number(w[1]===y[1]);
    t.both+=Number(w[0]===y[0]&&w[1]===y[1]);
  }
  for(const [s,scene] of scenes.entries()){
    const tapes=words.map(w=>{
      const record={};
      const z=signal(net,w,scene,{record}).map(quantize);
      assert.equal(z[0],0);
      return {z,history:record.history};
    });
    for(const [i,w] of words.entries()){
      const {z,history}=tapes[i];
      rows.push({word:i,z});score('intact',z,w);
      if(!s)traces.push({w,z,read:classify(z),history:Array.from(history)});
      if(noCopy)continue;
      score('crossOff',signal(net,w,scene,{cross:true}).map(quantize),w);
      score('unitDelay',signal(net,w,scene,{sync:true}).map(quantize),w);
      score('noCopy',signal(plain,w,scene).map(quantize),w);
      score('unmarked',signal(untagged,w,scene).map(quantize),w);
      for(let j=0;j<net.groups.length;j++){
        score('cut'+j,signal(net,w,scene,{out:j}).map(quantize),w);
        for(const [name,mask] of [['A',2],['B',1]]){
          const donor=i^mask;
          const altered=signal(net,w,scene,{replace:j,tape:tapes[donor].history});
          score('adopt'+j+name,altered.map(quantize),words[donor]);
        }
      }
    }
  }
  const information={ordered:distinguish(rows,z=>z.join(',')),
    counts:distinguish(rows,z=>z.slice().sort().join(',')),
    active:distinguish(rows,z=>z.filter(Boolean).length),
    one:Array.from({length:T},(_,i)=>distinguish(rows,z=>z[i])).sort((a,b)=>b.correct-a.correct)[0]};
  const roles=['a','b'].map((k,i)=>net.groups.flatMap((_,j)=>{
    if(!j||tests.intact.both<.9*rows.length)return [];
    const other=i?'a':'b',cut=tests['cut'+j];
    return tests.intact[k]-cut[k]>=128 && tests.intact[other]-cut[other]<=51.2?[j]:[];
  }));
  const edges=net.groups.map((_,i)=>net.groups.map(q=>q.ids.reduce((s,j)=>
    s+net.nodes[j].inputs.filter(e=>net.owners[e.from]===i).length,0)));
  console.log(seed,noCopy?'solo':'copies',volumes.map(v=>+v.toFixed(3)),roles,information);
  console.table(tests);
  return {seed,noCopy,volumes,roles,tests,information,edges,net,traces};
}
const results=frozen.lines.map(test);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({seed:720072,scenes,results})+'\n',{flag:'wx'});
