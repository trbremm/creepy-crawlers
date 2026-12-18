"use strict";
const Rings = (() => {
  const size = 48, blank = () => new Uint8Array(size * size);
  const glyph = ["..###", ".#..#", "#...#", "#..#.", "###.."];
  const marks = Array.from({length:12}, (_, i) => {
    const indices = [];
    glyph.forEach((row,y) => [...row].forEach((v,x) => {
      if (v === "#") indices.push(((4*i+y)%size)*size+(4*i+x)%size);
    }));
    return indices;
  });
  function put(grid, slot, word) {
    for (let k=0;k<4;k++)
      for (const i of marks[4*slot+k]) grid[i]=(word>>(3-k))&1;
  }
  function read(grid, slot=0) {
    let v=0;
    for (const indices of marks.slice(slot*4,slot*4+4)) {
      const bit=grid[indices[0]];
      if (indices.some(i=>grid[i]!==bit)) return null;
      v=2*v+bit;
    }
    return v;
  }
  function advance(grid, ticks, frames) {
    let a=grid.slice(), b=blank();
    for(let t=0;t<ticks;t++) {
      for(let y=0;y<size;y++) {
        const u=(y+47)%48*48, d=(y+1)%48*48, c=y*48;
        for(let x=0;x<size;x++) {
          const l=(x+47)%48,r=(x+1)%48,i=c+x;
          const n=a[u+l]+a[u+x]+a[u+r]+a[c+l]+a[c+r]+a[d+l]+a[d+x]+a[d+r];
          b[i]=+(n===3 || (a[i]? n===2:n===6));
        }
      }
      [a,b]=[b,a];
      if(frames) frames.push(a.slice());
    }
    return a;
  }
  function write(a,b,delay=192) {
    let g=blank();
    put(g,0,a); put(g,1,b);
    g=advance(g,96);
    put(g,0,0); put(g,1,0);
    return advance(g,delay);
  }
  function ask(memory,q,ticks=96,frames) {
    const g=memory.slice();
    put(g,2,q);
    if(frames) frames.push(g.slice());
    return advance(g,ticks,frames);
  }
  function display(answer,signal,present) {
    return "Reply "+answer+"  ·  "+(!present || signal===null?"First number unknown":signal===0?"Cue matches the first trace":"Cue differs from the first trace");
  }
  // Anatomical socket. No buds means no context storage. An idle reopening
  // has no access to the prior stimulus, including the displayed labels.
  function socket(previous, counts, input=null) {
    let grid=previous;
    for(const n of counts){
      if(!n) grid=null;
      else if(!grid) grid=blank();
    }
    if(grid && input!==null) grid=write(input,0);
    return grid;
  }
  return {blank,read,write,ask,advance,display,socket};
})();
if(typeof module!=="undefined") module.exports=Rings;
