// Run with Node 22. Infinite blank plane, finite support. One slot = (4,4).
const assert = require('node:assert/strict');
require('./brain.js');
require('./frozen.js');
require('./reader.js');
const brain = HighBrain.create(11, {...HighFreeze[11], weights:SwapReader});
const stride = 65536;
const xy = (x,y) => y*stride+x;
const xOf = p => p-Math.round(p/stride)*stride;
const offsets = [-1,0,1].flatMap(y=>[-1,0,1].map(x=>xy(x,y)));
const glyph = ['..###','.#..#','#...#','#..#.','###..'];
const shape = glyph.flatMap((row,y)=>[...row].flatMap((c,x)=>c==='#'?[xy(x,y)]:[]));
const ref = b => {
  const n=b.reduce((s,v)=>s+v,0)-b[4];
  return +(b[4] ? n===2||n===3 : n===3||n===6);
};
function step(board, predict) {
  const near = new Set();
  for(const p of board) for(const d of offsets) near.add(p+d);
  const out = new Set();
  for(const p of near) if(predict(offsets.map(d=>+board.has(p+d)))) out.add(p);
  return out;
}
function evolve(board,n,predict) {
  for(let i=0;i<n;i++) board=step(board,predict);
  return board;
}
function draw(anchors) {
  const cells=new Set();
  for(const a of anchors) for(const p of shape) cells.add(p+xy(a,a));
  return cells;
}
function toggle(s,a) {
  if(!s.delete(a)) s.add(a);
}
function advance(anchors,shift) {
  const out=new Set();
  for(const a of anchors) for(const d of [-shift,shift]) toggle(out,a+d);
  return out;
}
function difference(a,b) {
  let n=0;
  for(const p of a) if(!b.has(p)) n++;
  for(const p of b) if(!a.has(p)) n++;
  return n;
}
function strip(board) {
  return new Set([...board].filter(p=>xOf(p)>=2 && xOf(p)<=5));
}
// At t=12 the strip x=2..5 can only depend on x=-10..17.
// Input stamps span 4i..4i+4, so only i=-3..4 can contribute.
function windows() {
  let wrong=0, first=null;
  for(let mask=0;mask<256;mask++) {
    const anchors=[];
    for(let i=0;i<8;i++) if(mask & (1<<i)) anchors.push(4*(i-3));
    const delta=difference(strip(evolve(draw(anchors),12,ref)),strip(draw(advance(anchors,2))));
    if(delta) {wrong++; first??={anchors,delta};}
  }
  return {wrong,first};
}
function scan() {
  let errors=0,cutErrors=0;
  for(let i=0;i<512;i++) {
    const bits=offsets.map((_,k)=>(i>>k)&1);
    errors+=brain.predict(bits)!==ref(bits);
    cutErrors+=brain.predict(bits,true)!==ref(bits);
  }
  assert.equal(errors,0);
  return {errors,cutErrors};
}
function line(anchors,left,right) {
  let text='';
  for(let i=left;i<=right;i+=4) text+=anchors.has(i)?'#':'.';
  return text;
}
function experiment(word) {
  assert.match(word,/^(?=[01]{1,4}$)(?=.*1)[01]+$/);
  const start=[...word].flatMap((v,i)=>v==='1'?[4*i]:[]);
  let cells=draw(start), anchors=new Set(start), groups=new Set([0]);
  const frames=[];
  for(let tick=0;tick<=192;tick+=12) {
    if(tick) {
      // The lower layer sees only the actual previous cells.
      cells=evolve(cells,12,brain.predict);
      anchors=advance(anchors,2);
    }
    assert.deepEqual(cells,draw(anchors));
    if(tick%48===0) {
      if(tick) groups=advance(groups,8);
      assert.deepEqual(cells,draw([...groups].flatMap(g=>start.map(a=>a+g))));
      frames.push({tick,cells:cells.size,slots:line(anchors,-32,44),groups:[...groups].sort((a,b)=>a-b)});
    }
  }
  return frames;
}
// Use the word itself as the unit in a second copy of its layout.
function nest(word) {
  const pattern=[...word].flatMap((b,i)=>b==='1'?[4*i]:[]);
  const start=pattern.flatMap(x=>pattern.map(y=>4*x+y));
  let cells=draw(start);
  const frames=[];
  for(let tick=0;tick<=192;tick+=12) {
    if(tick) cells=evolve(cells,12,brain.predict);
    if(tick===0 || tick===192) {
      const expected=tick===0?start:start.flatMap(a=>[a-32,a+32]);
      assert.deepEqual(cells,draw(expected));
      frames.push({tick,cells:cells.size,slots:line(new Set(expected),-32,92)});
    }
  }
  return frames;
}
module.exports={brain,xy,offsets,draw,evolve,scan,difference};
if(require.main===module) {
  const checks=scan();
  const closure=windows();
  const pair=draw([0,4]), moved=draw([0]);
  for(const p of draw([4])) moved.add(p+1);
  const target=draw([-2,6]);
  const displaced=evolve(moved,12,brain.predict);
  const controls={
    displacedPopulation:displaced.size,
    aligned:difference(evolve(pair,12,brain.predict),target),
    displaced:difference(displaced,target),
    cutFirstTick:difference(step(pair,b=>brain.predict(b,true)),step(pair,ref)),
    cutBlank:brain.predict(Array(9).fill(0),true)
  };
  const word=process.argv[2]??'1101';
  console.log(JSON.stringify({checks,closure,controls,word,frames:experiment(word),nested:nest(word)},null,2));
  assert.equal(closure.wrong,0);
}
