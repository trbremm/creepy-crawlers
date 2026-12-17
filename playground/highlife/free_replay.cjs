const assert=require('node:assert/strict');
const {xy,scan,difference}=require('./super.cjs');
const {initial,join,live,near,coords,step,read}=require('./uncut.cjs');
const {launch}=require('./arrival.cjs');
const {births}=require('./contact.json');
const example=births.find(e=>e.forced!==7);
const p=xy(...example.p);
const g=launch(...example.args);
function play(v,tick) {
  let s=join(initial(v),g),base=initial(v),incoming=g;
  let changed=null,contact=null;
  const rows=[];
  for(let t=1;t<=384;t++) {
    if(t===example.t) {
      assert(!s.has(p));
      const host=near(base,p),object=near(incoming,p);
      assert(!difference(s,join(base,incoming)));
      assert(!host.some(k=>object.includes(k)));
      contact={t,host:host.map(coords),incoming:object.map(coords)};
    }
    s=tick(s);
    if(!contact) {
      base=step(base); incoming=step(incoming);
    }
    if(t===example.t) {
      contact.born=s.has(p);
      changed=new Set(s);
      if(!changed.delete(p)) changed.add(p);
    } else if(changed) changed=tick(changed);
    if(t%96===0) rows.push([t,s.size,read(s,-t/6),changed?read(changed,-t/6):null]);
  }
  return {contact,rows};
}
const checks=scan(),rows=[false,true].map(v=>play(v,live));
assert.deepEqual(rows,[false,true].map(v=>play(v,step)));
console.log(JSON.stringify({checks,example,glider:[...g].map(coords),rows},null,2));
