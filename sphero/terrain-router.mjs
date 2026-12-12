// Load the same two classic scripts, in the same order as the arena.
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
const source=['moire_data','tree_core'].map(name=>
  readFileSync(new URL('../docs/volume/'+name+'.js',import.meta.url),'utf8'));
export default runInNewContext(source.join('\n')+'\nTreeCore');
