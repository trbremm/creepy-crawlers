// A two by two sheet with two opposing faces. No reward table in the layout.
function read(g){
  if(![1,2,3,4].includes(g?.version)||Object.keys(g).sort().join()!=='mobility,version'||
     !Array.isArray(g.mobility)||g.mobility.length!==8||
     !g.mobility.every(x=>Number.isFinite(x)&&x>=.85&&x<=1.15))
    throw Error('Invalid pressure sheet');
  const sites=[];
  function site(name,leak){
    sites.push({name,leak,edges:[]});
    return sites.length-1;
  }
  const link=(to,from,gain,gate=-1,sensitivity=1)=>
    sites[to].edges.push({from,gain,gate,sensitivity});
  const first=[site('row0',.85),site('row1',.85)];
  const second=[site('col0',0),site('col1',0)];
  const reward=site('consequence',0);
  const out=[site('out0',.25),site('out1',.25)];
  const slow=[],cross=[],echo=[];
  for(let i=0;i<2;i++)for(let j=0;j<2;j++){
    const u=site('cross'+i+j,.55);
    cross.push(u);
    link(u,second[j],1,first[i],2);
    for(let k=0;k<2;k++){
      const n=slow.length;
      const e=site('return'+i+j+k,[.68,.88,.98,.98][g.version-1]),m=site('store'+i+j+k,.998);
      slow.push(m);echo.push(e);
      // A biased pair of valves on opposite faces. Local pressure opens
      // one side while reducing flow through its opposing contact.
      link(out[k],u,.5*g.mobility[n]);
      link(out[k],u,.5*g.mobility[n],m,2);
      link(e,out[k],1,u,3);
      link(e,out[1-k],-1,u,3);
      link(m,reward,.65,e,12);
    }
  }
  if(g.version===4){
    const vent=site('release',.7);
    link(vent,reward,1,reward,3);
    for(const e of echo)link(e,e,-.98,vent,3);
  }
  return {sites,first,second,reward,out,slow,cross,echo};
}
module.exports={read};
