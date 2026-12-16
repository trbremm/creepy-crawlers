// Experimental local growth law. Only tissue variables are read.
// Each contact keeps a running estimate for both sides of one distinction.
function estimate(pair){return (pair[0]+1)/(pair[1]+2);}
function addObservation(pair,y){pair[0]+=y;pair[1]++;}
export function pressure(board,mode='seam',saved){
  const n=board.bonds.length, p=board.material;
  const sites=saved?.sites??board.bonds.map(([a,b],k)=>{
    const edges=[];
    for(let j=0;j<n;j++){
      if(j===k||!board.bonds[j].slice(0,2).some(v=>v===a||v===b))continue;
      edges.push({j,pools:[[0,0],[0,0]],credit:0});
    }
    return {pool:[0,0],edges,wait:0,dose:0};
  });
  const fade=Math.exp(-.1/board.body.tag);
  let previous=saved?.previous??Array(n).fill(0);
  const peaks=saved?.peaks??Array(n).fill(0);
  function listen(s){
    let best=-1,score=0;
    for(let k=0;k<n;k++){
      const site=sites[k];
      if(site.wait>0){
        site.dose=Math.max(site.dose,s.dose);
        site.wait*=fade;
        if(site.wait<.4){
          const y=Number(site.dose>.35), baseline=estimate(site.pool);
          for(const e of site.edges){
            const pool=e.pools[e.side], forecast=estimate(pool);
            e.credit+=(baseline-y)**2-(forecast-y)**2;
            addObservation(pool,y);
            if(Math.min(...e.pools.map(v=>v[1]))>=5&&e.credit>=3&&e.credit>score){
              best=k;score=e.credit;site.winner=e.j;
            }
          }
          addObservation(site.pool,y);
          site.wait=0;
        }
      }
      if(!site.wait&&s.tag[k]>.45*p.contraction&&previous[k]<=.45*p.contraction){
        site.wait=1;site.dose=0;
        for(const e of site.edges){
          const trace=mode==='cut'?0:previous[mode==='self'?k:e.j];
          const index=mode==='self'?k:e.j;
          e.level=mode==='absolute'?.25*p.contraction:Math.max(p.yield_strain,peaks[index]/2);
          e.side=Number(trace>e.level);
        }
      }
    }
    for(let k=0;k<n;k++)peaks[k]=Math.max(peaks[k]*fade**.01,s.tag[k]);
    previous=s.tag.slice(0,n);
    return best;
  }
  return {listen,sites,save:()=>structuredClone({sites,previous,peaks})};
}
