const fs=require('node:fs'),assert=require('node:assert/strict');
const K=require('../docs/frankenbolt/listening.js');
const frames=require('./results/tap_geometry_ear.json');
const rows=[],sensor={},ideal=[0,0,0];
function score(counts,label,answer){
  counts[!answer?2:answer===label?0:1]++;
}
const omit=(ps,i)=>ps.filter((_,j)=>i!==j).map(t=>t+317*i);
for(let loss=0;loss<5;loss++){
  const line=new K.Listener();
  for(const [name,w] of Object.entries(K.words)){
    const ps=K.example(w);
    const examples=ps.map((_,i)=>omit(ps,i)).filter((_,i)=>i!==loss);
    const counts=[2,3,4].map(n=>K.assemble(examples.slice(0,n)).length);
    const candidates=K.assemble(examples);
    if(candidates.length===1){
      assert.deepEqual(candidates[0],ps);
      assert(line.teach(name,candidates[0]));
    }
    rows.push({loss,name,counts});
  }
  for(const [name,w] of Object.entries(K.words)){
    const read=line.hear(omit(K.example(w),loss));
    score(ideal,name,read.answer);
    Object.assign(rows.find(r=>r.loss===loss&&r.name===name),read);
  }
  for(const f of frames)if(f.name&&f.loss===loss)
    score(sensor[f.d]??=[0,0,0],f.name,line.hear(f.ps).answer);
}
assert.deepEqual(K.assemble([[0,250,500,750],[100,350,600,850]]),[]);
assert(K.assemble([[0,250,500,750],[0,250,500,1000]]).length>1);
assert.deepEqual(ideal,[20,0,0]);
const subsets={};
for(const [name,w] of Object.entries(K.words)){
  const ps=K.example(w), parts=ps.map((_,i)=>omit(ps,i));
  const bySize=subsets[name]={};
  for(let mask=1;mask<32;mask++){
    const sample=parts.filter((_,i)=>mask>>i&1);
    if(sample.length<2)continue;
    const c=K.assemble(sample);
    const totals=bySize[sample.length]??={unique:0,multiple:0,underdetermined:0};
    totals[c.length===1?'unique':c.length?'multiple':'underdetermined']++;
    if(c.length===1)assert.deepEqual(c[0],ps);
  }
}
const result={rows,ideal,sensor,subsets};
console.log(JSON.stringify(result));
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(result,null,2),{flag:'wx'});
