import {readFileSync} from 'node:fs';
import {isDeepStrictEqual} from 'node:util';
import parent from './kraken_curiosity.cjs';
import {validate} from '../docs/kraken/local-returns.js';
const preset=name=>JSON.parse(readFileSync(new URL('../docs/kraken/'+name+'.json',import.meta.url)));
export const genome={format:'kraken-plastic-1',parent:parent.genome,arbor:preset('inward'),local:preset('local')};
export function read(g){
  if(g.format!=='kraken-plastic-1'||Object.keys(g).sort().join()!=='arbor,format,local,parent'||
    !isDeepStrictEqual(g.arbor,preset('inward')))throw Error('Invalid growth layout');
  const {nodes,plasticity}=parent.read(g.parent);
  return {nodes,plasticity:{...plasticity,arbor:{...g.arbor,origin:'edge'},local:validate(g.local)}};
}
