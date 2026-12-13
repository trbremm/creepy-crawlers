const fs=require('node:fs'),assert=require('node:assert/strict');
const ear=require('../docs/bolt/tapear.js'), W=require('../docs/bolt/tapear-weights.js').hard;
const lang=require('../docs/bolt/tapwords.js');
assert.deepEqual(lang.possible([0,1.2]).sort(),['again','me','stop']);
assert.equal(lang.checked([0,1.2],[0,1.2]),null);
const labels=[...Object.keys(lang.words),'quick','spaced','single','hum','step','quiet'];
function sample(label,d,seed){
  if(label.length>2)return ear.record(label,d,seed);
  const r=ear.rng(seed+33000000), onsets=[1.29];
  for(const letter of label)onsets.push(onsets.at(-1)+Math.max(.13,lang.gaps[letter]+r.normal(0,.05)));
  return ear.record('phrase',d,seed,null,onsets);
}
function report(data){
 for(const d of [0,.25,1]){
  const rows=data.filter(x=>x.d===d);
  for(const [name,set,keys] of [
    ['word',rows.filter(r=>r.label.length===2),['first','pair','checked','partial']],
    ['legacy',rows.filter(r=>['quick','spaced'].includes(r.label)),['old','twice']],
    ['control',rows.filter(r=>!r.truth),['pair','checked','partial','old','twice']]]){
    console.log(d,name,set.length,...keys.map(k=>[k,set.filter(x=>x[k] && x[k]===x.truth).length,set.filter(x=>x[k] && x[k]!==x.truth).length]));
  }
 }
}
if(!process.argv[2]){report(require('./results/tapwords_fresh.json'));process.exit(0);}
const data=[];
for(const [i,d] of [1,.25,0].entries()){
 for(const batch of [5601,6103,7321]){
  for(const [j,label] of labels.entries())for(let k=0;k<24;k++){
    const seed=batch*10000+i*2000+j*100+k*2;
    const truth=lang.words[label]||({quick:'follow',spaced:'stop'})[label]||null;
    const a=sample(label,d,seed), b=sample(label,d,seed+1);
    const {pulses,answer}=lang.listen(ear,W,a.rows,b.rows);
    const [u,v]=pulses;
    const checked=lang.checked(u,v);
    const overlap=lang.possible(u).filter(x=>lang.possible(v).includes(x));
    const partial=overlap.length===1?overlap[0]:checked;
    const old=ear.rhythm(u)==='listen'?null:ear.rhythm(u);
    const next=ear.rhythm(v)==='listen'?null:ear.rhythm(v);
    const twice=old&&next&&old!==next?null:old||next;
    data.push({batch,seed,d,label,truth,pulses,first:lang.read(u),pair:answer,checked,partial,old,twice});
  }
  console.log('Finished',d,batch);
 }
}
report(data);
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
