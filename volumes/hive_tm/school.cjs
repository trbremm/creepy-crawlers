'use strict';
const {develop}=require('../genome_colonies.cjs');
const {sense,search}=require('./grow.cjs');
const {fit,predict}=require('./read.cjs');
const fs=require('node:fs');
const teacher=JSON.parse(fs.readFileSync(0,'utf8'));
const rows=fn=>Array.from({length:9},(_,i)=>fn(Math.floor(i/3),i%3));
const direct=rows((q,s)=>[0,1,2].flatMap(k=>[+(q===k),+(s===k)]).concat(Array(6).fill(0)));
const raw=fit(direct,teacher.counter).weights;
const brains=[11,29,47].map(seed=>{
  let first;
  const g=search(seed,X=>{
    const f=fit(X,teacher.counter);
    first ??= X.map(x=>predict(f.weights,x));
    return f.score;
  });
  const net=develop(g),X=rows((q,s)=>sense(net,q,s));
  const {weights}=fit(X,teacher.counter);
  const alternate=fit(X,teacher.alternate).weights;
  return {seed,g,weights,alternate,first};
});
console.log(JSON.stringify({direct:direct.map(x=>predict(raw,x)),brains},null,2));
