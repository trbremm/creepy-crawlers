"use strict";
const {trial,rows,cast}=require("./inquiry.cjs");
const {lesson,gifts}=JSON.parse(require("node:fs").readFileSync(0,"utf8"));
const practice={};
for(const [name,policy] of Object.entries(gifts)){
  // All see the same menu and local constant and inverter. A tutor can
  // answer for the socket or lend its ordinary experimental port.
  const providers=cast.slice(2,4);
  if(name==="answer") providers.unshift({id:"tutor",gene:lesson.answer.join("")});
  const material=name==="dependent"?{tree:lesson.method,help:true}:policy;
  practice[name]=trial({...material,providers,initial:null,menu:rows});
}
console.log(JSON.stringify(practice));
