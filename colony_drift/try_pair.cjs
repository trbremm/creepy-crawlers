"use strict";
// Local scratch stores. Each invocation starts a new pair.
const {pair}=require("./witnesses.cjs");
const [kind="shared",bits="00",...steps]=process.argv.slice(2);
if(!["shared","sync","independent","linked"].includes(kind)||!/^[01]{2}$/.test(bits))
  throw Error("Choose shared, sync, independent or linked and a two-bit initial state.");
const actions=steps.length?steps:["A000","B!","A000","B!","A000"];
if(actions.length>10||!actions.every(s=>/^[AB](!|[01]{3})$/.test(s)))
  throw Error("Use up to ten actions like A000 or B!");
const p=pair(kind,...[...bits].map(Number));
console.log("action    raw    receiver    passed");
for(const action of actions){
  const i=Number(action[0]==="B");
  if(action.endsWith("!")){
    p.pulse(i);
    console.log(action,"     toggle");
  } else {
    const [raw,y,pass]=p.read(i,[...action.slice(1)].map(Number));
    console.log(action,"   ",raw,"     ",y,"         ",pass);
  }
}
console.log("cost",actions.length*3);
