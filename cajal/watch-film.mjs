import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_glands.cjs';
import {Sea} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';
const json=p=>JSON.parse(readFileSync(p));
const {nodes,plasticity}=mendel.read(json('kraken/results/glands-v1/genome.json'));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,plasticity);
const {final,evidence}=json('cajal/swim-first.json');
const frames=[];
for(let t=0;t<2800;t++){
  sea.step();
  frames.push({v:sea.brain.lobes.flatMap(l=>l.history[0]),center:sea.center,
    angle:sea.d.qpos[2],arms:sea.arms,food:sea.food,jet:sea.cmd.jet});
}
assert.equal(createHash('sha256').update(JSON.stringify(sea.save())).digest('hex'),final);
for(const eye of evidence){
  eye.rows.forEach((row,i)=>{
    const x=frames.slice(10*i,10*i+10).map(f=>f.v[row[0][0]]);
    assert.equal(Math.max(...x)-Math.min(...x),row[0][1]);
  });
  assert.deepEqual(frames.slice(2400).map(f=>f.v[eye.top]),eye.trace);
}
sea.close();
writeFileSync(process.argv[2],JSON.stringify(frames));
