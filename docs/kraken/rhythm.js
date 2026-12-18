// Local perturbation learning. A cell can change three signed delayed
// self-contacts. No shared oscillator, frequency estimate or motor index.
export function grow(seed,index){
  return {rng:(seed^Math.imul(index+1,0x9e3779b9))>>>0,left:0,
    weights:[0,0,0],noise:[0,0,0],average:0,score:0,count:0};
}
function random(c){
  c.rng=(Math.imul(1664525,c.rng)+1013904223)>>>0;
  return c.rng/4294967296;
}
export function echo(c,h,id,g,cut){
  if(!cut.readOnly&&!c.left){
    c.left=5+Math.floor(random(c)*5);
    c.count=c.left;
    c.score=0;
    for(let i=0;i<3;i++)c.noise[i]=random(c)<.5?-1:1;
  }
  let sum=0;
  for(let i=0;i<3;i++)sum+=h[i][id]*(c.weights[i]+(cut.readOnly?0:g.explore*c.noise[i]));
  return sum;
}
export function credit(c,x,m,g,cut){
  if(cut.readOnly)return;
  c.score+=g.activity*x*x-(m.bend-m.rest)**2;
  if(--c.left)return;
  const reward=c.score/c.count;
  const surprise=reward-c.average;
  c.average+=.2*surprise;
  if(!cut.noCredit)for(let i=0;i<3;i++){
    c.weights[i]=Math.max(-3,Math.min(3,c.weights[i]+g.rate*c.noise[i]*surprise));
  }
}
