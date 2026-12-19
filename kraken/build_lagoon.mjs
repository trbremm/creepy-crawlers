// Use a completed fresh childhood study to ship only the inherited tissue.
import {readFileSync,writeFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import mendel from '../mendel/kraken_childhood.cjs';
import {school,graft} from '../cajal/kraken_join.mjs';
import {Cortex} from '../docs/kraken/free.js';
const json=p=>JSON.parse(readFileSync(p));
const get=p=>JSON.parse(gunzipSync(readFileSync(process.argv[2]+'/rich-'+p+'.gz')));
const {nodes,plasticity}=mendel.read(json('kraken/results/childhood-v1/genome.json'));
const joined=new Cortex(nodes,plasticity).lobes;
joined.forEach((l,i)=>graft(l,get('solo'+i).arm));
const g=plasticity.ring,memory=school(g,[...get('film0'),...get('film125')],0);
joined[0].field=g.sites.map(()=>0);
g.sectors.forEach((a,i)=>joined[0].field[a.memory]=memory[i]);
writeFileSync('docs/kraken/lagoon-birth.json',JSON.stringify({nodes,plasticity,joined,xml:json('docs/tentacle/tent.json').xml[8]})+'\n');
