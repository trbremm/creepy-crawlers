"use strict";
// node astra_7bd319.cjs   (no dependencies)
const range = n => Array.from({length:n}, (_,i)=>i);
const K = range(4), D = range(8);
function random(seed) {
  let s = seed;
  return () => (s = (Math.imul(1664525,s)+1013904223)>>>0)/4294967296;
}
const matrix = (rows,r) => rows.map(()=>D.map(()=>r()-.5));
const dot = (a,b) => D.reduce((s,j)=>s+a[j]*b[j],0);
function probs(x) {
  const w = x.map(t=>Math.exp(t-Math.max(...x)));
  const z = w.reduce((a,b)=>a+b);
  return w.map(t=>t/z);
}
function pick(p,r) {
  let u = r();
  return K.find(i=>(u-=p[i])<0) ?? 3;
}
const best = x => x.indexOf(Math.max(...x));
const score = (a,b) => K.filter(i=>b[a[i]]===i).length/4;

// Separate bigram neural LMs. Each row gives two possible first words
// and their usual next word. Row alignment defines the game world only.
function train(seed,corpus) {
  const r=random(seed), H=matrix(D,r), W=matrix(K,r);
  const words=corpus.flatMap(row=>row.slice(0,2)).sort();
  const verbs=corpus.map(row=>row[2]).sort();
  const hidden = x=>H[words.indexOf(x)];
  const predict = h=>probs(W.map(w=>dot(w,h)));
  for(let t=0;t<12000;t++) {
    const row=corpus[Math.floor(4*r())], h=hidden(row[Math.floor(2*r())]);
    const y=r()<.08 ? Math.floor(4*r()) : verbs.indexOf(row[2]);
    const p=predict(h);
    for(const j of D) {
      let dh=0;
      for(const i of K) {
        const g=.04*((i===y)-p[i]);
        dh+=g*W[i][j];
        W[i][j]+=g*h[j];
      }
      h[j]+=dh;
    }
  }
  let correct=0;
  const states=corpus.map(row=>row.slice(0,2).map(x=>{
    const h=hidden(x);
    correct+=verbs[best(predict(h))]===row[2];
    return h.map(v=>v/Math.sqrt(dot(h,h)));
  }));
  return {states,correct};
}
function trial(seed) {
  const a=train(1000+seed,[["dog","hound","barks"],["bird","finch","chirps"],
    ["fish","trout","swims"],["cow","heifer","moos"]]);
  const b=train(3000+seed,[["chien","toutou","aboie"],["oiseau","pinson","chante"],
    ["poisson","truite","nage"],["vache","genisse","meugle"]]);
  const r=random(9000+seed), S=matrix(K,r), R=matrix(K,r);
  const send=h=>probs(S.map(w=>dot(w,h)));
  const receive=(m,v)=>probs(b.states.map(pair=>dot(R[m],pair[v])));
  function test(v) {
    const enc=a.states.map(pair=>best(send(pair[v])));
    const dec=K.map(m=>best(receive(m,v)));
    return {enc,dec,accuracy:score(enc,dec)};
  }
  const before=test(1);
  // Frozen models. Each head sees only its local states, action and
  // scalar team reward. Receiver uses one shared scorer across candidates.
  let last=0;
  for(let t=0;t<16000;t++) {
    const x=Math.floor(4*r()), h=a.states[x][0];
    const p=send(h), m=pick(p,r), q=receive(m,0), y=pick(q,r);
    const reward=Number(x===y), step=.08*(reward-.25);
    if(t>=15000) last+=reward;
    for(const i of K) for(const j of D) {
      S[i][j]+=step*((i===m)-p[i])*h[j];
      R[m][j]+=step*((i===y)-q[i])*b.states[i][0][j];
    }
  }
  return {seed,lmCorrect:a.correct+b.correct,before:before.accuracy,
    last:last/1000,seen:test(0),held:test(1)};
}
const runs=range(32).map(trial);
const mean=f=>runs.reduce((s,t)=>s+f(t),0)/runs.length;
const summary={lmMode:mean(t=>t.lmCorrect/16),before:mean(t=>t.before),
  last:mean(t=>t.last),seen:mean(t=>t.seen.accuracy),
  held:mean(t=>t.held.accuracy),perfect:runs.filter(t=>t.held.accuracy===1).length,
  constant:mean(t=>score([0,0,0,0],t.held.dec)),
  otherReceiver:mean(t=>mean(u=>u===t?0:score(t.held.enc,u.held.dec))*32/31)};
console.log(JSON.stringify({summary,runs},null,2));

