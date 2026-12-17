// Node 22. Two fixed collecting windows. Transfer any contents, even debris.
const assert=require('node:assert/strict');
const {scalar,ring,stamp,join,shelter}=require('./delivery.cjs');
const {scan,difference}=require('./super.cjs');
const {xy,pair,near,shape,score,advance}=require('./regulation.cjs');
const q=xy(13,5), challenge=[4,5,6].map(y=>xy(14,y));
function collect(board) {
  return [0,2].map(i=>new Set([...shelter(board,i,0)].map(p=>p+(1-i)*16*81)));
}
function read(cells) {
  for(let w=0;w<16;w++) if(!difference(cells,shape(w))) return w;
  return -1;
}
function assay(parent,tick,delay=4,flip=false) {
  const phase=advance(parent,delay,tick);
  const exposed=join(phase,challenge);
  const next=tick(exposed);
  const natural=next.has(q);
  if(flip&&!next.delete(q)) next.add(q);
  const end=advance(next,95-delay,tick);
  return {neighbours:near(exposed,q).map(pair),natural,alive:end.size,
    children:collect(end).map(read),delta:difference(end,join(stamp(0,read(parent)),stamp(2,read(parent))))};
}
function passage(founders,n,tick,stress=true) {
  let pool=founders;
  const log=[];
  for(let i=0;i<=n;i++) {
    const row={};
    for(const cells of pool) {
      const w=read(cells);
      row[w]=(row[w]||0)+1;
    }
    log.push(row);
    if(i===n) break;
    pool=pool.flatMap(cells=>{
      const phase=advance(cells,4,tick);
      const end=advance(stress?join(phase,challenge):phase,92,tick);
      return collect(end);
    });
  }
  return log;
}
function run(tick) {
  // Seed the same parent with and without a single disturbance.
  const seeded=join(shape(5),[xy(16,11)]);
  const origin=advance(seeded,96,tick);
  const normal=advance(shape(5),96,tick);
  const mutant=collect(origin)[0], ancestor=collect(normal)[0];
  assert.equal(read(mutant),7);
  assert.equal(read(ancestor),5);
  const pool=[ancestor,mutant];
  const test={};
  for(const a of [...pool,shape(13),shape(14),shape(15)]) {
    test[read(a)]={intact:assay(a,tick),toggle:assay(a,tick,4,true)};
  }
  const uninterrupted=advance(origin,96,tick);
  const births=collect(advance(join(advance(shape(14),4,tick),challenge),92,tick));
  assert.equal(read(births[0]),15);
  assert.deepEqual(assay(births[0],tick),test[15].intact);
  return {origin:[0,1,2,3,4].map(i=>read(new Set([...shelter(origin,i,0)].map(p=>p+(1-i)*16*81)))),
    uncutAt192:[0,1,2,3,4].map(i=>read(new Set([...shelter(uninterrupted,i,0)].map(p=>p+(1-i)*16*81)))),
    test,stress:passage(pool,2,tick),neutral:passage(pool,2,tick,false)};
}
function variants() {
  const occupied=shape(15),hits=[];
  let trials=0;
  for(let w=1;w<=15;w++) if(w!==7)
    for(let y=-1;y<=17;y++) for(let x=-1;x<=17;x++) {
      const p=xy(x,y);
      if(occupied.has(p)||!near(occupied,p).length) continue;
      trials++;
      const end=advance(join(shape(w),[p]),96);
      if(score(end,7)) hits.push([w,x,y,end.size,score(end,7)]);
    }
  return {trials,hits};
}
if(process.argv[2]==='live') {
  const checks=scan(), result=run(ring.tick);
  assert.deepEqual(result,run(scalar));
  console.log(JSON.stringify({checks,result},null,2));
} else {
  const result=run(scalar);
  const shift=Array.from({length:12},(_,t)=>[t,...[5,7].map(w=>assay(shape(w),scalar,t).children.filter(k=>k===w).length)]);
  const pass=passage([shape(5),shape(7)],5,scalar);
  console.log(JSON.stringify({result,shift,pass,variants:variants()},null,2));
}
