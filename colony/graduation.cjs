"use strict";
// This process has no ancestral channel or answers. Only the strategy is read.
const {trial,rows,vector}=require("./inquiry.cjs");
const C=require("../docs/colony/colony.js"), I=require("../docs/colony/inquiry.js");
const gift=JSON.parse(require("node:fs").readFileSync(0,"utf8"));
const body=[C.anatomy[0][0],...C.anatomy[2].slice(1)];
const menu=[0,2,7,5].map(i=>rows[i]);
const base={initial:null,menu,scale:3,body};
function graduate(material,n){
  const providers=["00","01"].map((gene,j)=>({gene,id:"new"+n+"-"+j}));
  const first=trial({...base,...material,providers});
  if(!first.id) return {first};
  const changed=[{id:first.id,gene:"00"},{id:"replacement"+n,gene:"01"}];
  const check=C.session(changed);
  const review=[7,5].map(i=>{
    const t=C.world(3,body).sense(rows[i]), r=check.ask(first.id,t.wire);
    return {row:rows[i],reply:r.output,pass:t.accept(r.output)};
  });
  const repair=review.some(t=>!t.pass)?trial({...base,...material,providers:changed}):null;
  const child=JSON.parse(JSON.stringify(material));
  const retest=trial({...base,...child,providers:[{id:"grandchild"+n,gene:"01"}],menu:menu.slice().reverse()});
  return {first,review,repair,retest};
}
const populations=Object.fromEntries(Object.entries(gift).map(([name,material],i)=>[name,graduate(material,i)]));

// A controlled violation of the stationary unary assumption between two probes.
const history=[];
for(const [gene,i] of [["10",0],["00",2]]){
  const t=C.world(1).sense(rows[i]), y=C.session([{id:"a",gene}]).ask("a",t.wire).output;
  history.push({row:rows[i],y,pass:t.accept(y)});
}
const stale={history,next:I.choose(gift.inherited.tree,rows,[0,1],"0111",body[0]),
  live:vector(["0111",["00",body[0]],"z"])};

// Same failure for two different internal breaks. A third hypothesis
// represents a stuck receiver. No fault label enters the reader.
const source=body[0], inverse=["10",source], direct=["01",source];
const hypotheses=[
  [["1001","x","y"],["10",["1001","x","y"]],["0111",["10",["1001","x","y"]],"z"]],
  [source,direct,["0111",direct,"z"]],
  [source,inverse,["00","z"]]
];
function diagnose(observe,allowTap){
  let pool=hypotheses.slice(),log=[];
  const available=[2,0,1].flatMap(pin=>rows.map(row=>({pin,row})));
  while(pool.length>1){
    const test=available.find(({pin,row})=>{
      const split=new Set(pool.map(h=>C.read(h[pin],row))).size>1;
      return C.read(gift.inherited.tree,[1,+split,+(pin===2||allowTap)]);
    });
    if(!test) break;
    const value=observe(test);
    pool=pool.filter(h=>C.read(h[test.pin],test.row)===value);
    log.push({...test,value,left:pool.length});
  }
  return {log,survivors:pool.map(h=>hypotheses.indexOf(h))};
}
const diagnosis=hypotheses.map(h=>{
  const observe=({pin,row})=>C.read(h[pin],row);
  const inside=diagnose(observe,true),outside=diagnose(observe,false);
  const slot=inside.survivors[0];
  const fixed=structuredClone(h[2]);
  const board=slot===2?["0111",h[1],"z"]:fixed;
  if(slot===0) board[1][1]=source;
  if(slot===1) board[1][0]="10";
  return {before:vector(h[2]),outside,inside,board,after:vector(board)};
});

// A guild asks which scientific community respects a sealed test.
// Compile its witnessed choice as a child of a local demand switch.
const candidates=[["0001","x","y"],gift.inherited.tree];
function guild(genes){
  const s=C.session(genes.map((gene,i)=>({id:String(i),gene,offer:true})),{width:3});
  const probe=rows.find(r=>new Set(genes.map(g=>C.read(g,r))).size===2);
  const winner=s.offers.find(p=>s.ask(p.id,probe).output===Number(probe.every(Boolean)));
  const board=["0001",genes[+winner.id],"w"];
  return {probe,events:s.events,board,child:C.rows(4).map(r=>C.read(board,r)).join("")};
}
const recursive=[guild(candidates),guild(candidates.slice().reverse())];
console.log(JSON.stringify({populations,stale,diagnosis,recursive}));
