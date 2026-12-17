// Reference population enumeration. Group identical sets with multiplicity.
// The name of a shape never determines whether it is propagated.
const {xy,shape,near,advance}=require('./regulation.cjs');
const {join,shelter}=require('./delivery.cjs');
const assert=require('node:assert/strict');
const key=s=>[...s].sort((a,b)=>a-b).join(',');
const words=new Map(Array.from({length:16},(_,i)=>[key(shape(i)),i]));
const challenge=[4,5,6].map(y=>xy(14,y));
function add(pop,cells,n) {
  const id=key(cells);
  if(!pop.has(id)) pop.set(id,{cells,n:0});
  pop.get(id).n+=n;
}
function transfer(pop,board,n) {
  for(const i of [0,2]) {
    const cells=new Set([...shelter(board,i,0)].map(p=>p+(1-i)*16*81));
    add(pop,cells,n);
  }
}
function experiment(founders,delay,override=null) {
  const log=[];
  let pop=founders;
  for(let generation=0;generation<=5;generation++) {
    const counts={},next=new Map();
    for(const [id,{cells,n}] of pop) {
      const w=words.get(id)??-1;
      counts[w]=(counts[w]||0)+n;
      if(generation===5) continue;
      let end;
      if(delay===null) end=advance(cells,96);
      else {
        const first=advance(join(advance(cells,delay),challenge),1);
        // Diagnostic controls only. Same site and operation in every dish.
        if(override===true) first.add(xy(13,5));
        if(override===false) first.delete(xy(13,5));
        end=advance(first,95-delay);
      }
      transfer(next,end,n);
    }
    assert.equal(Object.values(counts).reduce((a,b)=>a+b),230*2**generation);
    log.push(counts);
    pop=next;
  }
  return log;
}
const cohort=new Map(), occupied=shape(15);
for(let y=-1;y<=17;y++) for(let x=-1;x<=17;x++) {
  const p=xy(x,y);
  if(occupied.has(p)||!near(occupied,p).length) continue;
  assert.equal(advance(new Set([p]),96).size,0);
  transfer(cohort,advance(join(shape(5),[p]),96),1);
}
const empty=new Map();
transfer(empty,advance(new Set(challenge),92),1);
assert.deepEqual([...empty.keys()],['']);
console.log(JSON.stringify({exposed:experiment(cohort,4),sham:experiment(cohort,null),
                            earlier:experiment(cohort,0),forced:experiment(cohort,4,true),
                            blocked:experiment(cohort,4,false)},null,2));
