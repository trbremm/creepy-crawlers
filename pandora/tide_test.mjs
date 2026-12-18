// Run from the checkout root. Numeric evidence comes before the gallery.
import {readFileSync} from "node:fs";
import {inflateSync} from "node:zlib";
import assert from "node:assert/strict";
import {grounds,regions} from "../davinci/grounds.mjs";
import {tides,printTide,spread} from "../escher/tide.mjs";
const load=f=>JSON.parse(readFileSync(f,"utf8"));
const graph=load("escher/butterfly/plate.json");
function reed(v){
  const mask=inflateSync(Buffer.from(v.snap.at(-1).ink,"base64"));
  const doubled=new Uint8Array(mask.length*4);
  for(let i=0;i<doubled.length;i++)doubled[i]=mask[Math.floor(i/(4*v.w))*v.w+Math.floor(i%(2*v.w)/2)];
  return regions(doubled,v.w*2,v.h*2);
}

function stats(g,mask,budget){
  const count=mask.reduce((s,x)=>s+x,0);
  assert.equal(count,budget);
  let interior=0;
  for(let i=0;i<g.n;i++){
    if(g.stroke[i])assert.equal(mask[i],1);
    if(mask[i]&&g.labels[i]>1&&g.d[i]>8)interior++;
  }
  // Fraction of third-scale print pixels inside a paper cell and
  // at least 8 units from a vein that retain a dark mark.
  let marked=0,all=0;
  for(let y=1;y<g.h-1;y+=3)for(let x=1;x<g.w-1;x+=3){
    const i=y*g.w+x;
    if(g.labels[i]<=1||g.d[i]<=8)continue;
    all++;
    let s=0;
    for(const a of [-1,0,1])for(const b of [-1,0,1])s+=mask[i+a+b*g.w];
    if(s>=3)marked++;
  }
  return {count,interior,marked,all};
}
function diff(a,b,g,h){
  let changed=0,far=0;
  for(let i=0;i<a.length;i++)if(a[i]!==b[i]){
    changed++;
    if(g.d[i]>8&&h.d[i]>8&&g.labels[i]>1&&h.labels[i]>1)far++;
  }
  return {changed,far};
}
const g=grounds(graph),m=grounds(graph,-40);
assert.equal(g.fields.length,m.fields.length);
const plate=(z,k=400)=>spread(z,tides(z,"grain"),k);
const p=plate(g),moved=plate(m);
const base=printTide(g,p,60032),edit=printTide(m,moved,60032),held=printTide(m,p,60032);
const results={cells:g.fields.length,stages:{},edit:diff(base,edit,g,m),held:diff(base,held,g,m),
               recomputed:diff(edit,held,m,m),reed:{}};
for(const [name,pattern] of Object.entries({bare:tides(g,"bare"),bands:tides(g),grain:tides(g,"grain"),grown:p,flow:spread(g,tides(g,"flow"),1200)})){
  results.stages[name]=stats(g,printTide(g,pattern,60032),60032);
}
stats(m,edit,60032);stats(m,held,60032);
let local=0,remote=0;
for(let i=0;i<g.n;i++)if(p.pigment[i]!==moved.pigment[i]){
  if([5,7].includes(g.labels[i])||[5,7].includes(m.labels[i]))local++;else remote++;
}
results.pigment={local,remote};
assert.ok(local>0&&remote===0);
assert.deepEqual(printTide(grounds(graph),plate(grounds(graph)),60032),base);
for(const seed of [11,29,47]){
  const trials=load("escher/ink/calibrated/Reed-"+seed+".json");
  const masks={},meshes={},runs={};
  for(const key of ["area","motor","sameTime"]){
    const z=meshes[key]=reed(trials[key]);
    const layer=plate(z);
    const ink=masks[key]=printTide(z,layer,55872);
    runs[key]={...stats(z,ink,55872),cells:z.fields.length,thick:stats(z,printTide(z,layer,55872,false),55872).marked};
  }
  for(const key of ["motor","sameTime"])runs[key].againstArea=diff(masks.area,masks[key],meshes.area,meshes[key]);
  results.reed[seed]=runs;
}
console.log(JSON.stringify(results,null,2));
