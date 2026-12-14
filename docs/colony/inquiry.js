// The gate sees a hole, a local change at the sink and permission.
(function(root){
"use strict";
const C=typeof module==="undefined"?root.Colony:require("./colony.js");
const gene=["00000001","x","y","z"];
function sensitive(sink,z){
  return C.read(["0110",[sink,["00","x"],"x"],[sink,["11","x"],"x"]],[z]);
}
function choose(tree,rows,seen,sink,source,help=false){
  if(rows.length>8) throw Error("menu");
  const s=help?C.session([{id:"guild",offer:true,gene:tree}],{width:3}):null;
  const scores=rows.map(row=>{
    const pins=[Number(!seen.includes(C.read(source,row))),sensitive(sink,row[2]),1];
    return s?s.ask(s.offers[0].id,pins).output:C.read(tree,pins);
  });
  if(s) s.close();
  return {scores,index:scores.indexOf(1),calls:s?s.cost:0};
}
// Inline the two memory bits w,v and the permission pin q for compilation.
function organ(tree,source,sink){
  const mux=["00110101",source,"w","v"];
  const change=["0110",[sink,["00","z"],"z"],[sink,["11","z"],"z"]];
  return [tree[0],["10",mux],change,"q"];
}
const api={gene,choose,sensitive,organ};
if(typeof module==="undefined") root.Inquiry=api;
else module.exports=api;
})(globalThis);
