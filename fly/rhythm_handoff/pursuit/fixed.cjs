'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const results={};
for(const name of ['pilot','seed29','seed47']){
  const make=require('./'+name+'.cjs');
  const input=(hunger,x,y,flow=[0,0])=>({cue:[x,y], hunger,flow,dt:.001,height:.18});
  let maxMirrorError=0,maxFlowError=0;
  const rows=[];
  for(const hunger of [0,1]){
    let cutErrors=0;
    const differences=[];
    for(let i=0;i<=14142;i++){
      const s=i/10000,a=input(hunger,s,0), expected=+(hunger&&s>.1);
      const u=make.urge(a);
      assert.ok(u>=0 && u<=1);
      if(+(u>.5)!==expected) differences.push(i);
      if(+(make.urge(a,true)>.5)!==expected) cutErrors++;
    }
    const grid=[.0,.03,.09,.1,.11,.21,.65,1,1.4].map(s=>{
      const a=input(hunger,.6*s,.8*s), b=input(hunger,.6*s,-.8*s);
      const urge=make.urge(a);
      const left=make()(a), right=make()(b);
      maxMirrorError=Math.max(maxMirrorError,Math.abs(urge-make.urge(b)),
        Math.abs(left[0]-right[0]),Math.abs(left[1]+right[1]),Math.abs(left[2]-right[2]));
      for(const flow of [[.35,-.6],[-.35,.6]]){
        const moved=make()({...a,flow});
        maxFlowError=Math.max(maxFlowError,Math.abs(urge-make.urge({...a,flow})));
        assert.equal(moved[2],left[2]);
      }
      return {strength:s,urge};
    });
    rows.push({hunger,differences,cutErrors,grid});
  }
  assert.equal(maxMirrorError,0);
  assert.equal(maxFlowError,0);
  if(name==='pilot'){
    assert.equal(rows[0].differences.length,0);
    assert.ok(rows[1].differences.every(i=>i>1000&&i<1010));
    assert.ok(rows[1].cutErrors>1000);
  }
  results[name]={maxMirrorError,maxFlowError,rows};
}
fs.writeFileSync(__dirname+'/fixed.json',JSON.stringify(results,null,2)+'\n');
