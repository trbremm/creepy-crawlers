import {tank} from '../docs/kraken/feeding.js';
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {rectangles,stretch} from './spectrum.mjs';
function contacts(sea){
  const found=[[],[]];
  for(let n=0;n<sea.d.ncon;n++){
    const c=sea.d.contact.get(n);
    const [a,b]=Array.from(c.geom).sort((x,y)=>x-y);
    if(a>=1&&a<=64&&b>=65&&b<=66)found[b-65].push(a-1);
    c.delete?.();
  }
  return found;
}
export function run({id,school,sea,folder,offer,job}){
  const gaps=rectangles()[0];
  const born=school(1,gaps,[-1,0,1].map(offset=>gaps.map(d=>stretch(d+offset,id+1))));
  sea.restore(born);
  sea.brain.cut.lock=true;
  if(job!=='mouth'){
    const lean=job==='lean'||job==='longFeed';
    for(const mode of (job==='filmFeed'?['live']:lean?['live','frozen']:['live','frozen','empty'])){
      sea.restore(born);
      Object.assign(sea.brain.cut,{lock:true,noGlandLearning:mode==='frozen'});
      const lab=tank(sea,{calories:mode==='empty'?0:.25,rate:id+1,
        ...(lean?{calories:.15,rounds:job==='longFeed'?64:32,orientation:-1}:{})});
      const frames=[];
      while(!lab.done()){
        lab.step();
        if(job==='filmFeed'&&lab.result().ticks%4===0)frames.push({center:sea.center,arms:sea.arms,angle:sea.d.qpos[2],
          food:sea.food,energy:sea.energy,meals:sea.meals,t:lab.result().ticks,hit:contacts(sea),level:sea.brain.lobes[0].retention.level});
      }
      delete sea.sense;
      const result=lab.result();
      assert.equal(result.meals,sea.meals);
      console.log(mode,id,result.timeline.map(r=>r.result).join(''),sea.energy);
      if(job==='filmFeed')writeFileSync(folder+'/film.json',JSON.stringify({result,frames}));
      else writeFileSync(folder+'/'+(job==='longFeed'?'long-':lean?'lean-':'')+mode+id+'.json',JSON.stringify(result)+'\n');
    }
    return;
  }
  const rows=[];
  for(let k=0;k<8&&sea.energy>0;k++){
    const meals=sea.meals,start=sea.energy;
    sea.foodCount=1;
    offer(0,k%2?-1:1,1.14,1.53);
    sea.mj.mj_forward(sea.m,sea.d);
    const overlap=contacts(sea)[0].length;
    let closest=10,longest=0,count=0;
    for(let i=0;i<200;i++){
      sea.step();
      const [x,z]=sea.center,[u,v]=sea.food[0];
      closest=Math.min(closest,Math.hypot(u-x,v-z));
      count=contacts(sea)[0].length?count+1:0;
      longest=Math.max(longest,count);
      if(sea.meals>meals||sea.energy<=0)break;
    }
    rows.push({k,start,end:sea.energy,overlap,longest,closest,eaten:sea.meals-meals});
    sea.foodCount=0;sea.place(0,[20,20]);sea.mj.mj_forward(sea.m,sea.d);
    sea.step();
  }
  console.log(id,rows.map(r=>[r.overlap,r.longest,r.eaten]));
  writeFileSync(folder+'/mouth'+id+'.json',JSON.stringify(rows)+'\n');
}
