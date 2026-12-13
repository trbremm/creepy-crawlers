const fs=require('node:fs'),assert=require('node:assert/strict');
const ear=require('../docs/bolt/tapear.js'), W=require('../docs/bolt/tapear-weights.js').hard;
const lang=require('../docs/bolt/tapwords.js');
assert.equal(lang.pair([0],[0,.25,.5]),'here');
assert.equal(lang.pair([0,.25,.5],[0,1.2,2.4]),null);
assert.equal(lang.read([0,1.2]),null);
assert.equal(lang.read([0,1.2],'letter'),'L');
const labels=['S','M','L',...Object.keys(lang.words),'single','quiet','step','hum'];
function sample(label,d,seed){
  if(label.length>2)return ear.record(label,d,seed);
  const r=ear.rng(seed+33000000), onsets=[1.29];
  for(const letter of label)onsets.push(onsets.at(-1)+Math.max(.13,lang.gaps[letter]+r.normal(0,.05)));
  return ear.record('phrase',d,seed,null,onsets);
}
function report(data){
 for(const d of [0,.25,1]){
  for(const type of ['letter','word','control']){
    const rows=data.filter(x=>x.d===d&&x.type===type);
    console.log(d,type,rows.length,...['first','second','pair'].map(k=>[k,rows.filter(x=>x[k] && x[k]===x.truth).length,rows.filter(x=>x[k] && x[k]!==x.truth).length]));
  }
 }
}
const data=[];
for(const [i,d] of [0,.25,1].entries()){
 for(const batch of [873,1567,4231]){
  for(const [j,label] of labels.entries())for(let k=0;k<24;k++){
    const seed=batch*10000+i*2000+j*100+k*2;
    const type=label.length===1?'letter':label.length===2?'word':'control';
    const mode=type==='letter'?'letter':'word';
    const truth=type==='control'?null:lang.words[label]||label;
    const a=sample(label,d,seed), b=sample(label,d,seed+1);
    const {pulses,answer}=lang.listen(ear,W,a.rows,b.rows,mode);
    data.push({batch,seed,d,label,truth,type,onsets:[a.taps,b.taps],pulses,first:lang.read(pulses[0],mode),second:lang.read(pulses[1],mode),pair:answer});
  }
  console.log('Finished',d,batch);
 }
}
report(data);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
