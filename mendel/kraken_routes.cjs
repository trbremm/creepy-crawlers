const parent=require('./kraken_rhythm.cjs');
function read(g){
  if(![1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21].includes(g?.version)||Object.keys(g).sort().join()!=='gain,orders,parent,periods,persist,rate,version'||
    ![g.rate,g.persist,g.gain].every(Number.isFinite)||g.rate<=0||g.rate>1||
    g.persist<0||g.persist>1||g.gain<0||g.gain>200||
    ![g.periods,g.orders].every(a=>Array.isArray(a)&&a.length===2&&a.every(Number.isInteger))||
    !g.periods.every((p,i)=>p>=3&&p<=32&&g.orders[i]>0&&2*g.orders[i]<p))
    throw Error('Invalid phase tissue');
  if(g.version>=4&&(g.periods.join()!=='5,7'||g.orders.join()!=='2,3'))throw Error('Invalid spectrum');
  const {nodes,plasticity}=parent.read(g.parent);
  const {periods,orders,persist,rate,gain}=g;
  const routes={periods,orders,persist,rate,gain,coupled:g.version>=2};
  if(g.version===3)routes.beat=true;
  if(g.version>=4)Object.assign(routes,{spectrum:true,untapered:g.version>=5});
  if(g.version>=6)routes.retention={short:.92,learning:1,slope:g.version===6?6:gain};
  if(g.version>=8)routes.retention.taste={turnover:.25,rate:.15,grip:5};
  if(g.version===9||g.version===10)routes.retention.taste.unit=g.version===9 ? .15 : .075;
  if(g.version>=11)routes.retention.expect={sites:256,rate:.25,gain:.15};
  const tissue={...plasticity,routes};
  if(g.version>=12)tissue.pressureOrgan={mobility:.18,gauge:42,scale:.11,
    activity:2,taste:4,spread:.4,adapt:.04,gain:.18};
  if(g.version>=13)tissue.pressureOrgan.shunt=.6;
  if(g.version>=14){
    const sheet=require('./pressure_grove.cjs').read({version:1,depth:g.version===14?6:4});
    tissue.grove={sheet,hold:.995,sensitivity:4};
  }
  if(g.version>=16){
    // Identical local pressure pairs at every segment. No target addresses.
    tissue.touchTrace={sites:[{leak:0,edges:[]},{leak:.95,edges:[]}],
      inhibition:8,threshold:.5};
  }
  if(g.version>=17)tissue.surf=require('./kraken_surf.cjs').grow();
  if(g.version>=18){
    tissue.touchTrace.residual=true;
    tissue.surf.exchange=.08;
  }
  if(g.version>=19){
    const skin=tissue.touchTrace;
    skin.delays=[0];
    for(let i=1;i<8;i++){
      const from=skin.delays[i-1];
      skin.delays.push(skin.sites.length);
      skin.sites.push({leak:0,edges:[{from,gain:1,gate:-1}]});
    }
    skin.echo=skin.delays.map(()=>{
      const index=skin.sites.length;
      skin.sites.push({leak:.99,edges:[]});
      return index;
    });
    if(g.version>=20)skin.pool={gain:.25,sensitivity:.8,balanced:g.version===21};
    tissue.surf={...require('./kraken_surf.cjs').grow({channels:skin.pool?4:10,rate:.06}),exchange:.08};
  }
  return {nodes,plasticity:tissue};
}
module.exports={read};
