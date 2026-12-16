'use strict';
// An optional regulatory locus for genome_buds. No access to clocks or future income.
const fields=['drive','neighbors','delay','price','shortfall'];
function inherit(r, locus) {
  const child={...locus};
  if(r()<.1) child.square=!child.square;
  for(const key of fields) if(r()<.2) child[key]=Math.max(0,Math.min(6,child[key]+(r()<.5?-1:1)));
  if(locus.fraction!=null && r()<.2)
    child.fraction=Math.max(0,Math.min(1,locus.fraction+(r()<.5?-1:1)/64));
  if(locus.deficit!=null && r()<.1) child.deficit=!child.deficit;
  return child;
}
function bid(g, drive, neighbors, delay, price, cash) {
  return g.drive*(g.square?drive*drive:drive) + g.neighbors*neighbors + g.delay*delay
    - g.price*price - g.shortfall*Math.max(0,price-cash);
}
// Any binary grouping passes just one contender upwards. IDs break exact ties.
function join(a,b) {
  return !a || b.score>a.score || (b.score===a.score && b.id<a.id) ? b : a;
}
function contest(tree) {
  return Array.isArray(tree) ? tree.map(contest).reduce(join) : tree;
}
function accumulate(g,c) {
  const increment=g.council.deficit?Math.max(0,g.divide-c.e)/g.divide:1;
  c.wait=(c.wait||0)+increment;
}
function allocation(c,winner,supply,claims,fraction) {
  return supply*((1-fraction)*c.claim/claims+fraction*Number(c.id===winner));
}
function elect(g,cells,flow,mode='live',audit=null) {
  const signals=cells.map(c=>c.incoming.reduce((s,n)=>s+n.claim,0)/Math.max(1,c.incoming.length));
  const bids=cells.map((c,i)=>{
    const others=signals[mode==='shiftClaims'?(i+1)%cells.length:i];
    const reverse=mode==='reverseTies';
    return {id:reverse?-c.id:c.id,cell:c.id,
      score:bid(g.council,c.claim,others,c.wait||0,Math.max(0,g.divide-c.e),flow)};
  });
  // Parents always precede their children. A dead parent starts a new root.
  const best=new Map(bids.map(b=>[b.cell,b]));
  let winner;
  for(let i=cells.length-1;i>=0;i--){
    const {parent,id}=cells[i], local=best.get(id);
    if(best.has(parent))best.set(parent,join(best.get(parent),local));
    else winner=join(winner,local);
  }
  if(audit){
    if(contest(bids)!==winner)throw Error('Hierarchy changed winner');
    audit.ticks++;
    for(const c of cells)if(best.has(c.parent) && best.get(c.id).cell!==winner.cell &&
      cells.some(n=>n.parent===c.id))audit.different++;
  }
  return winner.cell;
}
module.exports={inherit,bid,join,contest,elect,accumulate,allocation};
