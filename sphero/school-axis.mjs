import {writeFileSync} from 'node:fs';
import {trial, ring} from './axis-fixtures.mjs';
import {forwardProjection} from '../docs/bolt/recall/target.js';
import {start} from '../docs/bolt/recall/course.js';

const records=[];
const cost=r=>100*(r.total-r.targets)+25*r.hits+r.seconds+2*r.yaw+.4*r.drive;
for(const seed of [11,23,47])for(const speed of [-.16,0,.16]){
  for(const offset of [0,15])for(const fixture of ring(.23,seed,offset)){
    const x=forwardProjection({pos:start,th:-Math.PI/2},fixture.course[0]);
    const costs=[false,true].map(reverse=>cost(trial({...fixture,speed},()=>reverse)));
    records.push([x,speed,...costs].map(v=>+v.toFixed(5)));
  }
}
writeFileSync('docs/bolt/recall/axis-weights.js','// node sphero/school-axis.mjs\nexport default [\n'+
  records.map(row=>'  '+JSON.stringify(row)).join(',\n')+'\n];\n');
