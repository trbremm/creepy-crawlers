const axes = Array.from({length: 12}, (_,i) => [Math.cos(i*Math.PI/6), Math.sin(i*Math.PI/6)]);
const mean = xs => xs.reduce((a,b) => a+b,0)/xs.length;

export function arena(activity,outcomes,enabled) {
  const contributions = outcomes.map((v,i) => enabled[i] ? activity[i]*v*8 : 0);
  // A fixed forward beacon and two independent signed writes to the same ring.
  const cells = axes.map(([x]) => 0.12*x + contributions[0]*x + contributions[1]*x);
  const goal = [0,1].map(k => 2*mean(cells.map((v,i) => v*axes[i][k])));
  return {contributions,goal};
}
