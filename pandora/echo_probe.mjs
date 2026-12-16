import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
import {create} from '../volumes/fractal.mjs';

const folder=process.argv[2];
const board=JSON.parse(readFileSync(folder+'/board.json'));
const results=[];
for(const seed of [11,29,47]){
  const {events,assay,rows}=JSON.parse(gunzipSync(readFileSync(folder+'/'+seed+'.json.gz')));
  const h=create(board);
  let pulse=null,index=0;
  for(const row of rows){
    const e=events[index];
    const project=e?.t===row.t;
    const before=project?h.save():null;
    const d=h.sense(row.acceleration,pulse);
    assert.deepEqual(d.request,row.request);
    const outcome=h.commit(row.delivered,project,e?.echo);
    pulse=null;
    if(!project)continue;
    assert.deepEqual(outcome.roots,e.roots);
    if(index<assay.n){
      const target=e.faces[0].map((x,i)=>(x-e.faces[1][i])*board.seam.gain/2);
      const projectCopy=echo=>{
        const f=create(board,before);
        f.sense(row.acceleration,null);
        return f.commit(row.delivered,true,echo).roots;
      };
      assert.deepEqual(projectCopy(null),e.cut);
      const variants={};
      const tips=n=>n.children.length?n.children.flatMap(tips):n.acceleration;
      const ideal=projectCopy(target).flatMap(tips);
      const cut=e.cut.flatMap(tips);
      for(const [name,values] of Object.entries(assay.values)){
        const v=projectCopy(values[index]).flatMap(tips);
        const dist=a=>Math.hypot(...v.map((x,j)=>x-a[j]));
        variants[name]={error:dist(ideal),change:dist(cut)};
      }
      results.push({seed,t:e.t,variants});
    }
    pulse=e.full;
    index++;
  }
}
console.log(JSON.stringify(results));
