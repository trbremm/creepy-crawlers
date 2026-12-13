/* Only adjacency, two internal readings and held inputs enter the update. */
const Poles = (() => {
  function random(seed) {
    return () => {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    };
  }
  function graph(seed, n=31) {
    const rand=random(seed), pick=k=>Math.floor(rand()*k);
    const g=Array.from({length:n},()=>[]);
    function join(i,j) {
      if(i===j || g[i].includes(j)) return false;
      g[i].push(j); g[j].push(i);
      return true;
    }
    for(let i=1;i<n;i++) join(i,pick(i));
    for(let left=10;left;) if(join(pick(n),pick(n))) left--;
    const order=g.map((_,i)=>i);
    for(let i=n-1;i>0;i--) {
      const j=pick(i+1);
      [order[i],order[j]]=[order[j],order[i]];
    }
    return order.map(i=>g[i].map(j=>order.indexOf(j)));
  }
  const sources=[[-.8,-.55],[.8,.55],[-.55,.8]];
  function scatter(g,pins,seed) {
    const rand=random(seed);
    return g.map((_,i)=>pins[i] || [rand()*2-1,rand()*2-1]);
  }
  function step(g,values,pins) {
    return g.map((links,i)=>{
      if(pins[i]) return pins[i];
      let a=0,b=0;
      for(const j of links) {a+=values[j][0]; b+=values[j][1];}
      return [(values[i][0]+a/links.length)/2,(values[i][1]+b/links.length)/2];
    });
  }
  function walk(g,start,pins,rand) {
    const path=[start];
    let i=start;
    while(!pins[i]) {
      i=g[i][Math.floor(rand()*g[i].length)];
      path.push(i);
    }
    return path;
  }
  function fraction([x,y],[[a,b],[c,d]]) {
    return ((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2);
  }
  return {random,graph,sources,scatter,step,walk,fraction};
})();
if(typeof module!=='undefined') module.exports=Poles;
