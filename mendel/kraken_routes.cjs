const parent=require('./kraken_rhythm.cjs');
function read(g){
  if(![1,2,3,6,7].includes(g?.version)||Object.keys(g).sort().join()!=='gain,orders,parent,periods,persist,rate,version'||
    ![g.rate,g.persist,g.gain].every(Number.isFinite)||g.rate<=0||g.rate>1||
    g.persist<0||g.persist>1||g.gain<0||g.gain>200||
    ![g.periods,g.orders].every(a=>Array.isArray(a)&&a.length===2&&a.every(Number.isInteger))||
    !g.periods.every((p,i)=>p>=3&&p<=32&&g.orders[i]>0&&2*g.orders[i]<p))
    throw Error('Invalid phase tissue');
  if(g.version>=6&&(g.periods.join()!=='5,7'||g.orders.join()!=='2,3'))throw Error('Invalid growth');
  const {nodes,plasticity}=parent.read(g.parent);
  const {periods,orders,persist,rate,gain}=g;
  return {nodes,plasticity:{...plasticity,routes:{periods,orders,persist,rate,gain,coupled:g.version>=2,...(g.version===6?{sprout:{floor:2}}:{}),...(g.version===7?{beat:true,depth:Math.floor(periods[0]*periods[1]/2)}:{}),...(g.version===3?{beat:true}:{})}}};
}
module.exports={read};
