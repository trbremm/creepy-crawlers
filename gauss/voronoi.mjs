// Reproduce with node gauss/voronoi.mjs. Unit-depth cross sections.
import {chambers} from '../volumes/power_cells.mjs';
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';

const h=Math.sqrt(3)/2;
for(const offset of [-.4,-.17,0,.17,.4]){
  for(const port of [0,1]){
    const c=chambers({kind:'local',offset},.18);
    const p=[0,0,0];
    p[port]=1e-6;
    assert.ok(Math.abs((1-c.step(p)[2])/1e-6-.18)<1e-6);
    c.reset();
    assert.deepEqual(c.step([.2,.2,.2]),[1,1,1]);
  }
}
const straight=chambers({kind:'straight'},.18);
assert.deepEqual(straight.rest,[1,1,1]);
assert.throws(()=>chambers({kind:'local',offset:.8},.18));

let svg='<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="510" viewBox="0 0 1020 510" font-family="Segoe UI, sans-serif" fill="#36291e">';
svg+='<rect width="1020" height="510" fill="#fff8e9"/>';
svg+='<text x="34" y="46" font-weight="700" font-size="29">How far does the sensing wall move?</text>';
svg+='<text x="35" y="79" font-size="18">The right cell gets the same pressure increase in each test. Dashed lines mark the walls at rest.</text>';
for(const [i,[kind,offset,title]] of [
  ['junction',0,'Centred junction'],['junction',.4,'Shorter right wall'],['local',.4,'Locally calibrated']
].entries()){
  const c=chambers({kind,offset},.18), old=c.polygons();
  const delta=1-c.step([0,.25,0])[2];
  const x=35+327*i, y=142, size=287;
  const point=([a,b])=>[x+size*(a+h)/(2*h),y+size*(h-b)/(2*h)];
  const points=poly=>poly.map(p=>point(p).map(v=>v.toFixed(2)).join(',')).join(' ');
  svg+='<text x="'+x+'" y="122" font-size="20" font-weight="600">'+title+'</text>';
  c.polygons().forEach((poly,j)=>{
    svg+='<polygon points="'+points(poly)+'" fill="'+['#ead8b8','#efaa6b','#91c9bc'][j]+'" stroke="#433a2b" stroke-width="2"/>';
  });
  for(const poly of old) svg+='<polygon points="'+points(poly)+'" fill="none" stroke="#674735" stroke-dasharray="4 4" stroke-width="1.5"/>';
  for(const [j,s] of c.sites.entries()){
    const [u,v]=point(s);
    svg+='<circle cx="'+u+'" cy="'+v+'" r="4" fill="#382619"/>';
  }
  svg+='<text x="'+(x+130)+'" y="178" font-size="18">Receiver</text>';
  svg+='<text x="'+(x+size-22)+'" y="402" text-anchor="end" font-size="18">Push</text>';
  svg+='<text x="'+x+'" y="465" font-size="19">Volume lost   <tspan font-weight="700">'+delta.toFixed(4)+'</tspan></text>';
}
svg+='<text x="35" y="496" font-size="15">One pressure step of +0.25  /  unit depth  /  dots mark fixed Voronoi sites</text></svg>';
writeFileSync(new URL('./voronoi.svg',import.meta.url),svg+'\n');
