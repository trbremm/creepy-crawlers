// Two parallel terminal pairs, one unit apart along the axis.
// A pulse crosses the join once. The receiver reads normalized distance weights.
function makeSeam(width=Math.sqrt(2/Math.log(7)), crossed=true) {
  const sources=[-1,1];
  const rows=sources.map(x=>{
    const target=crossed?-x:x;
    const w=sources.map(u=>Math.exp(-((target-u)**2+1)/(2*width**2)));
    return w.map(v=>v/(w[0]+w[1]));
  });
  let state=[0,0];
  return gap=>{
    state=rows.map(([a,b],i)=>a*state[0]+b*state[1]+(i===0?gap:-gap)/4);
    return (state[0]-state[1])/2;
  };
}
if (typeof module!=='undefined') module.exports=makeSeam;
