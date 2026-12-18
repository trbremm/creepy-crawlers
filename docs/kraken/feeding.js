// Tank schedule and physical nutrient transfer. Only delayed taste and
// pressure enter the senses. Both resources are free MuJoCo particles.
function contacts(sea){
  const found=Array(16).fill(false);
  for(let n=0;n<sea.d.ncon;n++){
    const c=sea.d.contact.get(n);
    const [a,b]=Array.from(c.geom).sort((x,y)=>x-y);
    if(a>=1&&a<=64&&b>=65&&b<=66)found[(b-65)*8+((a-1)>>3)]=true;
    c.delete?.();
  }
  return found;
}
export function tank(sea,{rate=1,calories=.25,rounds=24,period=8,orientation=1,withhold=0}={}){
  const start=sea.t,initial=sea.energy,life=241;
  const gene=sea.plasticity.routes.retention.taste;
  const timeline=[];
  const sense=sea.sense.bind(sea);
  let pulse=0,taste=null,spent=0,absorbed=0,meals=0;
  let row,streak,train;
  sea.sense=()=>({...sense(),pulse,taste});
  function clear(){
    sea.foodCount=0;
    for(let i=0;i<2;i++)sea.place(i,[20+i,20]);
    sea.mj.mj_forward(sea.m,sea.d);
  }
  function place(){
    const [x,z]=sea.center;
    sea.foodCount=2;
    for(let j=0;j<=60;j++){
      row.radius=1.53+.02*j;
      for(let i=0;i<2;i++){
        const a=sea.d.qpos[2]+(i?1:-1)*1.14;
        sea.place(i,[x+row.radius*Math.cos(a),z+row.radius*Math.sin(a)]);
      }
      sea.mj.mj_forward(sea.m,sea.d);
      if(!contacts(sea).some(Boolean))return;
    }
    throw Error('No clear placement');
  }
  function done(){return sea.energy<=0||sea.t-start>=rounds*life;}
  function step(){
    if(done())return;
    const age=sea.t-start,t=age%life;
    if(!t){
      const k=age/life, bits=[3,3,4,4][k%4];
      const rule=orientation*(Math.floor(k/period)%2?-1:1);
      const edible=rule*(age%2?-1:1)*(bits===3?1:-1);
      row={k,bits,rule,edible,start:sea.energy,result:'-'};
      timeline.push(row);
      train=[0];
      for(let j=0;j<3;j++){
        const d=(bits>>j)&1?14:19;
        train.push(40*j+3+((d-20)*rate+367)%35,40*(j+1));
      }
      streak=Array(16).fill(0);
    }
    pulse=Number(train.includes(t));
    if(t===124)place();
    const before=sea.energy;
    sea.step();
    taste=null;
    spent+=before-sea.energy;
    if(t===0)row.retention=sea.brain.lobes[0].retention.level;
    if(t===124)row.flow=sea.brain.lobes.map(l=>l.channel.flow);
    if(sea.foodCount&&sea.energy>0){
      const active=contacts(sea);
      streak=active.map((v,i)=>v?streak[i]+1:0);
      if(active.some(Boolean)&&row.touch===undefined)row.touch=t-124;
      const hits=streak.flatMap((v,i)=>v>=gene.grip?[i]:[]);
      if(row.k<withhold){
        if(hits.length&&row.at===undefined){row.at=t-124;row.hits=hits;}
        if(t>=229)clear();
      }else if(hits.length){
        row.at=t-124;
        row.hits=hits;
        const upper=hits.some(i=>i>=8),lower=hits.some(i=>i<8);
        const side=Number(upper)-Number(lower);
        const good=side===row.edible;
        row.result=!side?'=':good?'+':'x';
        if(side){
          taste=Array(8).fill(0);
          for(const h of hits)taste[h%8]=good?1:-1;
          if(good&&calories>0){
            row.intake=Math.min(1-sea.energy,calories);
            absorbed+=row.intake;
            sea.energy+=row.intake;
            sea.gut=Math.min(1,sea.gut+.3);
            sea.meals++;
            meals++;
          }
        }
        clear();
      }else if(t>=229)clear();
    }
    row.end=sea.energy;
    if(Math.abs(initial+absorbed-spent-sea.energy)>1e-8)throw Error('Energy mismatch');
  }
  return {step,done,result:()=>({initial,absorbed,spent,meals,ticks:sea.t-start,
    final:sea.energy,timeline})};
}
