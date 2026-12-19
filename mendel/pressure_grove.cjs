// Repeat a bifurcation in both directions. Each edge costs one time step.
// Leaves own their pressure. The roots have no access to a leaf address.
function read(g){
  if(g?.version!==1||!Number.isInteger(g.depth)||g.depth<1||g.depth>9||
     Object.keys(g).sort().join()!=='depth,version')throw Error('Invalid grove');
  const sites=[];
  function site(leak=0){
    sites.push({leak,edges:[]});
    return sites.length-1;
  }
  function link(to,from,gain=1,gate=-1,sensitivity=1){
    sites[to].edges.push({from,gain,gate,sensitivity});
  }
  function bank(){
    const leaves=[];
    function grow(d){
      const up=site(),down=site(),carrier=site();
      if(d){
        for(let j=0;j<2;j++){
          const child=grow(d-1);
          link(up,child.up);
          link(carrier,child.carrier);
          link(child.down,down);
        }
      }else{
        const port=site(),store=site(1),trace=site(.86);
        link(trace,port);
        link(up,port,1,store,3);
        link(carrier,port);
        link(store,down,1,trace,12);
        leaves.push({port,store,trace,up,down});
      }
      return {up,down,carrier};
    }
    const root=grow(g.depth),echo=site(.75);
    link(echo,root.up);
    return {leaves,root,echo};
  }
  const banks=[bank(),bank()];
  const [a,b]=banks;
  const out=site(.65),reward=site(),reflection=site();
  // Weak carrier bias lets an unpressurised branch make a first choice.
  link(out,a.root.up,1,b.root.up,3);
  link(out,a.root.carrier,.02);
  link(reflection,reward,1,out,400);
  link(a.root.down,reflection,1,b.echo,8);
  link(b.root.down,reflection,1,a.echo,8);
  return {sites,banks,out,reward,reflection};
}
module.exports={read};
