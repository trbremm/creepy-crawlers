const {xy}=require('./super.cjs');
const {join,word,near,read,initial,run}=require('./uncut.cjs');
const {launch}=require('./arrival.cjs');
const witness=require('./contact.json').births.find(e=>e.forced!==7);
const g=launch(...witness.args);
const area=word(15);
const counts={},hits=[];
for(let y=-1;y<=17;y++) for(let x=-1;x<=17;x++) {
  const p=xy(x,y);
  if(area.has(p)||!near(area,p).length) continue;
  const cells=join(initial(false),[p]);
  const start=run(cells,96);
  const a=read(start,-16),b=read(run(start,96),-32),c=read(run(join(cells,g),192),-32);
  const k=[a,b,c].join(',');
  counts[k]=(counts[k]||0)+1;
  if([a,b,c].includes(7)) hits.push({x,y,a,b,c});
}
console.log(JSON.stringify({counts,hits},null,2));
