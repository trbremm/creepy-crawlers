'use strict';
// Node bridge. A frozen brain can be read with no training data.
const {features,search}=require('./grow.cjs');
const {fit,predict}=require('./read.cjs');
const {develop,vary}=require('../genome_colonies.cjs');
const {random}=require('../genome_foragers.cjs');
const requests=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
function run({seed,y,brain}) {
  const score=X=>fit(X,y).score;
  if (!brain) {
    const g=search(seed,score);
    brain={g,weights:fit(features(g),y).weights};
  }
  const {g,weights}=brain;
  const read=(X,w=weights)=>X.map(row=>predict(w,row));
  const disconnected=structuredClone(g);
  // A lesion outside the mutation range: no pair can dock.
  disconnected.dock.reach=-1;
  const out={brain,bits:read(features(g)),cut:read(features(disconnected)),
    cross:read(features(g,{cross:true})),links:develop(g).links};
  out.distinct=new Set(features(g).map(String)).size;
  if(y){
    const first=features(vary(random(seed)));
    out.first=read(first,fit(first,y).weights);
    const raw=y.map((_,i)=>[Math.floor(i/9),i%9,...Array(10).fill(0)]);
    out.raw=read(raw,fit(raw,y).weights);
  }
  return out;
}
console.log(JSON.stringify(requests.map(run)));

