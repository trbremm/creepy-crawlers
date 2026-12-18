"use strict";
const Instruments=(()=>{
  const life=typeof module!=="undefined"?require("../two-rings/rings.js"):Rings;
  const round=(n,r)=>[Math.round(r*Math.sin(Math.PI*n/6)),-Math.round(r*Math.cos(Math.PI*n/6))];
  function draw(n){
    // Binary ink, 41x41. These are pixels, not coordinates or object IDs.
    const [dx,dy]=round(n,15);
    const bits=new Uint8Array(41*41);
    for(let y=-20;y<=20;y++)for(let x=-20;x<=20;x++){
      const along=(x*dx+y*dy)/225,across=Math.abs(x*dy-y*dx)/15;
      bits[(y+20)*41+x+20]=+((along>=0&&along<1&&across<1.4)||
        (x-dx)**2+(y-dy)**2<=12||x*x+y*y<=6);
    }
    return bits.join("");
  }
  function simulate(n){
    // Each observed part gets its own torus. The marker is a glider.
    const cells=life.blank(),[x,y]=round(n,15);
    for(const [a,b] of [[0,-1],[1,0],[-1,1],[0,1],[1,1]])
      cells[(24+y+b)*48+24+x+a]=1;
    return life.advance(cells,12).join("");
  }
  // An isolated upward interval relative to C. No sequence, audio or score.
  const intervals=["unison","minor second","major second","minor third",
    "major third","perfect fourth","tritone","perfect fifth","minor sixth",
    "major sixth","minor seventh","major seventh"];
  function instrument(key,emit){
    let table;
    function read(raw){
      if(!table)table=Array.from({length:12},(_,i)=>emit(i));
      const n=table.indexOf(raw);
      if(n<0||table.lastIndexOf(raw)!==n)throw Error("Ambiguous or unsupported observation");
      return n;
    }
    return {key,emit,read};
  }
  const adapters=[instrument("draw@1",draw),instrument("life@1",simulate),
    instrument("interval@1",n=>intervals[n])];
  return {adapters,keys:adapters.map(a=>a.key)};
})();
if(typeof module!=="undefined") module.exports=Instruments;
