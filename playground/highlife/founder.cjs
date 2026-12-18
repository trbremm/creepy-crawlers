// Ask whether an initial, separated moving pattern can replace the seed edit.
const {shift,join,initial,run,read,step}=require('./uncut.cjs');
const {launch}=require('./arrival.cjs');
const {difference}=require('./super.cjs');
function incoming(m,k,x,y) {
  return shift(launch(m,k,x,y),-20,20); // nominal centre at tick 20
}
function explore() {
  const starts=[],counts={},parent=initial(false),at4=run(parent,4);
  let tried=0;
  for(let m=0;m<2;m++) for(let k=0;k<4;k++)
    for(let x=4;x<=18;x++) for(let y=0;y<=14;y++) {
      const args=[m,k,x,y],g=incoming(...args);
      const s=join(parent,g);
      if(s.size!==parent.size+5||difference(run(s,4),join(at4,run(g,4)))) continue;
      tried++;
      const a=run(s,96),left=read(a,-16);
      counts[left]=(counts[left]||0)+1;
      if(left===7) {
        const b=run(a,96),c=run(b,192);
        starts.push({args,at192:read(b,-32),at384:read(c,-64),cells:[a.size,b.size,c.size]});
      }
    }
  return {tried,counts,starts};
}
module.exports={incoming};
if(require.main===module) console.log(JSON.stringify(explore()));
