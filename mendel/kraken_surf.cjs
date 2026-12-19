// Repeated sites along an arm. Connectivity stays fixed throughout life.
function grow({channels=2,spread=.18,rate=.16}={}){
  const sites=[];
  function site(leak=0){
    sites.push({leak,edges:[]});
    return sites.length-1;
  }
  function link(to,from,gain,gate=-1){
    sites[to].edges.push({from,gain,gate,sensitivity:1});
  }
  const bank=Array.from({length:8},()=>{
    const inlet=Array.from({length:channels},()=>site());
    const delay=inlet.map(x=>{const d=site();link(d,x,1);return d;});
    return {inlet,delay,output:site(),slow:Array.from({length:channels*5},()=>site(1))};
  });
  bank.forEach(({output,slow},i)=>{
    slow.forEach((s,k)=>{
      // Only homologous pressures communicate across locations.
      for(const j of [i-1,i+1])if(bank[j]){
        sites[s].leak-=spread;
        link(s,bank[j].slow[k],spread);
      }
      const source=bank[i+Math.floor(k/channels)-2];
      if(!source)return;
      link(output,s,1,source.inlet[k%channels]);
      // Last forecast and current touch meet the same delayed source.
      link(s,bank[i].inlet[0],rate,source.delay[k%channels]);
      link(s,output,-rate,source.delay[k%channels]);
    });
  });
  return {sites,bank};
}
module.exports={grow};
