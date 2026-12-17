const R=require("../docs/two-rings/rings.js");
const words=Array.from({length:15},(_,i)=>i+1);
const key=g=>Buffer.from(g).toString("base64");
const cache=new Map();
function inspect(g,q){
  const k=key(g)+":"+q;
  if(!cache.has(k)){
    const early=R.ask(g,q,95), exact=R.advance(early,1);
    cache.set(k,[early,exact,R.advance(exact,1),R.advance(exact,96)].map(x=>R.read(x)));
  }
  return cache.get(k);
}
const rows=[95,96,97,192].map(t=>({t,partner:0,match:0,falseMatch:0,invalid:0,blankMatches:0,swappedOld:0,swappedNew:0}));
const single=new Set(), twin=new Set();
for(const a of words) for(const b of words) if(a!==b){
  const main=R.write(a,b), context=R.write(a,0);
  const c=words.find(x=>x!==a && x!==b && (x^a^b)!==0);
  const other=R.write(c,0);
  if(key(main)!==key(R.write(c,c^a^b))) throw Error("unmatched control");
  single.add(key(main)); twin.add(key(main)+key(context));
  for(const q of words){
    const ans=inspect(main,q), flag=inspect(context,q);
    const swap=inspect(other,q), cut=inspect(R.blank(),q);
    rows.forEach((r,i)=>{
      if(q===a) {
        r.partner+=ans[i]===b;
        r.match+=flag[i]===0;
        r.swappedOld+=swap[i]===0;
      } else r.falseMatch+=flag[i]===0;
      if(q===c) r.swappedNew+=swap[i]===0;
      r.invalid+=flag[i]===null;
      r.blankMatches+=cut[i]===0;
    });
  }
}

// Council follow-up. Factor histories only after an exact cell comparison.
const delays=[];
for(const cycles of [1,2,4,8]){
  let same=0;
  for(const a of words){
    for(const b of [0,...words]) if(a!==b){
      const base=R.write(a,b);
      const later=R.write(a,b,96*cycles);
      same+=key(base)===key(later);
    }
  }
  delays.push({cycles,same,outOf:225});
}
let reversed=0, disconnected=0, spoofed=0;
for(const a of words) for(const b of words) if(a!==b){
  const first=R.write(a,0),second=R.write(b,0);
  const c=words.find(x=>x!==a && x!==b);
  const test=(grid,q)=>inspect(grid,q)[1]===0;
  reversed+=key(R.write(a,b))===key(R.write(b,a)) &&
    test(first,a) && !test(first,b) && !test(first,c) &&
    !test(second,a) && test(second,b) && !test(second,c);
  const reply=inspect(R.write(a,b),b)[1];
  disconnected+=R.display(reply,inspect(first,b)[1],false).includes("unknown");
  spoofed+=R.display(reply,inspect(first,b)[1],true).includes("differs") &&
    R.display(reply,inspect(second,b)[1],true).includes("matches");
}
console.log(JSON.stringify({single:single.size,twin:twin.size,rows,delays,reversed,disconnected,spoofed},null,2));
