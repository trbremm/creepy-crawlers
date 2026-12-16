'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {play}=require('./expiry.cjs');
const data=[];
for(const x of require('./results/expiry.json').filter(x=>x.kind==='true')){
 const {opts,wave,gap}=x,at=105+gap;
 // Same measured waveform, opposite scoring label. No latent label at the port.
 const interference=play(opts,wave,at,2,true,true);
 assert.deepEqual(JSON.parse(JSON.stringify(interference)),x.saved);
 const coast=play(opts,wave,at,2,false,false,false,true);
 assert.deepEqual(JSON.parse(JSON.stringify(coast.trace)),x.skip.trace);
 assert.equal(coast.dispatch,at+3);
 data.push({opts,gap,coast,interference});
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});

