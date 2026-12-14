"use strict";
const C=require("../docs/colony/colony.js"), I=require("../docs/colony/inquiry.js");
const assert=require("node:assert/strict");
const {tree}=require("./scientist.json");
// After an exposed, successful 000 there are two equally likely devices.
// Each consumer must predict whether the device is safe to trust. A wrong
// prediction costs four. Price is 1 or 3. Sharing serves one or two clients.
const buy=["0111",["10","x"],"y"]; // cheap OR shared
const menu=C.rows(3).reverse();
const [source,sink]=C.anatomy[0];
function request({gene,price,clients,policy,access=menu,budget=32}){
  const s=C.session([{id:"opaque",gene}],{price,budget});
  const decision=I.choose(tree,access,[0],sink,source);
  const wants=policy==="info"||policy==="private"||
    (policy==="need"&&C.read(buy,[+(price===3),+(clients===2)]));
  const outcomes=[];
  let state="hypothesis",guess=1;
  for(let j=0;j<clients;j++){
    if(decision.index<0) state=access.length?"indistinguishable":"missing";
    else if(policy==="need"&&!wants) state="too costly";
    else if(wants&&(policy==="private"||!j)){
      state="need observation";
      const t=C.world(1).sense(access[decision.index]);
      const r=s.ask("opaque",t.wire);
      if(s.valid(r)){guess=+t.accept(r.output);state="known"}
    }
    outcomes.push({state,guess});
  }
  const mistakes=outcomes.filter(o=>o.guess!==+(gene==="10")).length;
  return {outcomes,cost:s.cost,mistakes,loss:s.cost+4*mistakes,events:s.events};
}
const market=[];
for(const price of [1,3]) for(const clients of [1,2])
  for(const policy of ["act","info","private","need"]){
    const cases=["10","11"].map(gene=>request({gene,price,clients,policy}));
    const mean=cases.reduce((a,r)=>a+r.loss,0)/2;
    if(policy==="need") assert.equal(mean,Math.min(price,2*clients));
    market.push({price,clients,policy,mean,cases});
  }
const gaps=[{access:[]},{access:menu.filter(([x,y])=>x===y)},{budget:0}].map(o=>
  request({gene:"11",price:1,clients:1,policy:"need",...o}));
console.log(JSON.stringify({buy,market,gaps}));
