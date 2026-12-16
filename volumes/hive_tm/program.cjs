'use strict';
// After freezing the colony, teach nine indicator functions once.
// Compiling a new table just sums the indicators assigned to each class.
const {develop}=require('../genome_colonies.cjs');
const {sense}=require('./grow.cjs');
const {fit,predict}=require('./read.cjs');
function basis(g){
  const net=develop(g);
  const X=Array.from({length:9},(_,i)=>sense(net,Math.floor(i/3),i%3));
  const units=X.map((_,i)=>fit(X,X.map((_,j)=>Array(3).fill(+(i===j)))).weights.w[0][1]);
  function column(labels){
    return [0,1,2].map(k=>{
      const w=Array(13).fill(0);
      labels.forEach((v,i)=>{if(v===k) units[i].forEach((a,j)=>w[j]+=a);});
      return w;
    });
  }
  function compile(table){
    if(!Array.isArray(table)||table.length!==9||!table.every(row=>
      Array.isArray(row)&&row.length===3&&row.every(x=>[0,1,2].includes(x))))
      throw Error('Expected nine [write, move, state] rows with classes 0,1,2');
    return {g,weights:{w:[0,1,2].map(j=>column(table.map(row=>row[j])))}};
  }
  return {compile,X};
}
module.exports={basis};
if(require.main===module){
  const {brains}=require('./brains.json');
  for(const {g,seed} of brains){
    const {compile,X}=basis(g);
    let pass=0;
    for(let n=0;n<3**9;n++){
      const table=X.map((_,i)=>Array(3).fill(Math.floor(n/3**i)%3));
      const {weights}=compile(table);
      if(X.every((x,i)=>predict(weights,x).every(y=>y===table[i][0]))) pass++;
    }
    console.log(seed,pass,'of',3**9,'single-output assignments');
    if(pass!==3**9) process.exitCode=1;
  }
}
