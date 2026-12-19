// Matched physical forks. Sensing ports receive a pair once, never an answer.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p));
export function run({id,sea,folder,trial}){
  const host=read('kraken/results/omission-v1/start'+id+'.json');
  const {grove,pressureOrgan,...prior}=sea.plasticity;
  assert.deepEqual(prior,host.plasticity);
  const w=read(folder+'/worlds.json').filter(x=>x.depth===6)[id];
  const base=read(folder+'/6-'+w.seed+'.json');
  const twin=read(folder+'/bridge.json')[id];
  assert.equal(twin.name,'6-'+w.seed);
  for(const [panel,onset,r] of [['swim',12,1.53],['settled',124,1.53],['buffer',124,1.61]]){
    const rows=[];
    for(const across of [false,true])for(const target of [-1,1]){
      const pair=w.test.find(([i,j])=>w.labels[0][i]*w.labels[1][j]===target&&
        (twin.group.includes(i)!==twin.group.includes(64+j))===across);
      let common;
      for(const mode of ['live','twin','cut']){
        const school=structuredClone(host);
        school.energy=1;
        school.plasticity=sea.plasticity;
        school.lobes[0].grove={p:mode==='twin'?twin.state:base.state,terminal:0};
        assert.equal(school.lobes[0].grove.p.length,grove.sheet.sites.length);
        let pressure;
        const film=id===0&&panel==='settled'&&across&&target===-1&&mode!=='cut';
        const {before,first,at,held,frames}=trial(null,onset-1,{school,pair,clearance:onset===124,cut:{lock:true,blindGrove:mode==='cut'},
          angle:1.14,r,film,onsets:[],audit:true,window:110,
          observe:(body,t)=>{if(t===0)pressure=body.brain.lobes[0].grove.terminal;}});
        if(film)writeFileSync(folder+'/'+mode+'.frames',JSON.stringify(frames.slice(0,onset+65)));
        common??=before;
        assert.deepEqual(common,before);
        const expected=target*(mode==='twin'&&across?-1:1);
        assert.equal(Math.sign(pressure),expected);
        rows.push({pair,across,mode,expected,pressure,first,at,held:Math.min(25,held)});
        console.log(id,mode,pair,expected,first,at,held);
      }
    }
    writeFileSync(folder+'/'+panel+id+'.json',JSON.stringify(rows)+'\n');
  }
}
