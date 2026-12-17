// Read Turing's pinned modules without switching checkouts or changing his files.
const {execFileSync}=require('node:child_process');
const fs=require('node:fs'), path=require('node:path'), os=require('node:os');
const assert=require('node:assert/strict');
const revision='4abcd1d04ebd161763e380df8bcd74bc9053013b';
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'darwin-ring-'));
try {
  for(const name of ['brain.js','frozen.js','reader.js','super.cjs','memory.cjs']) {
    fs.writeFileSync(path.join(dir,name),execFileSync('git',['show',revision+':playground/highlife/'+name]));
  }
  const scan=require(path.join(dir,'super.cjs')).scan();
  const ring=require(path.join(dir,'memory.cjs')).torus(3);
  const step=cells=>ring.frame(ring.frame(cells));
  const results=[];
  for(const lane of [0,8]) {
    const sites={AB:[0,16],BC:[16,32],AC:[0,32],empty:[]};
    const expected=k=>ring.stamps(sites[k].map(p=>p+lane));
    const grown=step(ring.stamps([32+lane]));
    assert.deepEqual(grown,expected('AB'));
    for(const world of ['sham','once','B','C0','C8']) {
      const corners=world==='sham'?[]:[16,24];
      if(world==='C0'||world==='once') corners.push(32);
      if(world==='C8') corners.push(40);
      let cells=new Set(grown);
      const history=[];
      for(let hit=1;hit<=4;hit++) {
        const old=cells.size;
        if(world!=='once'||hit===1) for(const a of corners)
          for(let x=a;x<a+5;x++) for(let y=a;y<a+5;y++) cells.delete(x+48*y);
        const loss=old-cells.size;
        if(hit===1) assert.equal(loss,world==='sham'?0:12);
        cells=step(cells);
        const state=world==='sham'?'AB':world==='once'?'BC':
          world==='C'+lane && hit>=2?'empty':hit%2?'BC':'AB';
        assert.deepEqual(cells,expected(state));
        history.push({loss,after96:state,cells:cells.size});
      }
      results.push({lane,world,corners,history});
    }
  }
  console.log(JSON.stringify({revision,scan,results},null,2));
} finally {
  fs.rmSync(dir,{recursive:true,force:true});
}
