'use strict';
(function(root){
  const words={here:'SSSS',stop:'SSLS',again:'SLMS',me:'MSMM'};
  const gap={S:250,M:600,L:1200};
  function example(word,jitter=0,rng){
    const t=[0];
    for(const c of word)t.push(t.at(-1)+Math.max(130,gap[c]+(jitter?rng.normal(0,jitter):0)));
    return t;
  }
  // Only training receives a label. The line knows no gap alphabet or codebook.
  // Each tick advances a 17-sample-wide pulse by one 10 ms site.
  const width=16, step=10;
  function ticks(ps){
    if(!Array.isArray(ps)||ps.some((p,i)=>!Number.isFinite(p)||(i&&p<=ps[i-1])))
      throw Error('Expected ordered knock times in milliseconds');
    return ps.map(t=>Math.round((t-ps[0])/step));
  }
  class Listener {
    constructor(size=5){
      this.size=size;
      this.sites=[];
      this.branches=new Map();
    }
    teach(label,ps){
      const ts=ticks(ps);
      if(ts.length!==this.size||ts.at(-1)>420) return false;
      // At the last knock, older impulses are further down the line.
      const ages=ts.map(t=>ts.at(-1)-t).reverse();
      const branch=this.branches.get(label) || {label,count:0,means:ages,contacts:[]};
      const means=ages.map((a,i)=>branch.means[i]+(a-branch.means[i])/(branch.count+1));
      const contacts=means.map(Math.round);
      // One impulse must never activate two contacts of the same word.
      if(contacts.some((x,i)=>i && x-contacts[i-1]<=width))return false;
      for(const x of branch.contacts)this.sites[x].delete(branch);
      while(this.sites.length<=contacts.at(-1))this.sites.push(new Set());
      Object.assign(branch,{count:branch.count+1,means,contacts});
      this.branches.set(label,branch);
      for(const x of contacts)this.sites[x].add(branch);
      return true;
    }
    // Test the possible fourth arrival times before querying their scores.
    // Inputs in ms, one isolated phrase. This is a retrospective read.
    probe(hard,times){
      if(hard.length!==this.size-2)return [];
      return times.map(t=>{
        if(hard.some(h=>Math.abs(h-t)<120))return null;
        const ps=[...hard,t].sort((a,b)=>a-b);
        const {answer}=this.hear(ps);
        return {t,ps,answer};
      });
    }
    hear(ps){
      const ts=ticks(ps), peaks=[], empty={answer:null,peaks};
      if(!this.sites.length||ts.length<this.size-1||ts.length>this.size)return empty;
      // Sparse transport: visit each occupied site only when a pulse front
      // reaches it. Coincidences can still form after the last knock.
      const expiry=new Int32Array(this.sites.length).fill(-1);
      const counts=new Map(), seen=new Set(), retire=[];
      let head=0;
      for(let t=0;t<=ts.at(-1)+this.sites.length;t++){
        while(head<retire.length && retire[head][0]<t){
          const [end,x]=retire[head++];
          if(expiry[x]===end)for(const b of this.sites[x])counts.set(b,counts.get(b)-1);
        }
        for(const start of ts){
          const x=t-start, site=this.sites[x];
          if(!site?.size)continue;
          if(expiry[x]<t)for(const b of site)counts.set(b,(counts.get(b)||0)+1);
          expiry[x]=t+width;
          retire.push([t+width,x]);
        }
        if(t>=ts.at(-1))for(const [b,n] of counts){
          if(n===ts.length && !seen.has(b)){
            peaks.push({label:b.label,lag:(t-ts.at(-1))*step});
            seen.add(b);
          }
        }
      }
      return {answer:peaks.length===1?peaks[0].label:null,peaks};
    }
  }
  // Exact grid only. Two distinct k-of-(k+1) shapes must overlap
  // in k-1 places. Try every shared anchor, then check all sightings.
  function assemble(fragments){
    const rows=fragments.map(ticks), a=rows[0];
    if(!a?.length||rows.some(r=>r.length!==a.length||new Set(r).size!==r.length))return [];
    const b=rows.find(r=>r.some((t,i)=>t!==a[i]));
    if(!b)return []; // repeated copies alone cannot locate a missing endpoint
    const candidates=new Map();
    for(const x of a)for(const y of b){
      const union=[...new Set([...a,...b.map(t=>t+x-y)])].sort((u,v)=>u-v);
      if(union.length!==a.length+1)continue;
      const sites=union.map(t=>t-union[0]);
      if(rows.every(r=>sites.some(s=>r.every(t=>sites.includes(s+t)))))
        candidates.set(sites.join(),sites.map(t=>t*step));
    }
    return [...candidates.values()];
  }
  function strongest(mask,p,mode='guided'){
    const peaks=[];
    for(let i=1;i<mask.length-1;i++){
      const q=mask[i];
      if(!q||p[i]>.5||p[i]<=p[i-1]||p[i]<p[i+1])continue;
      if(mode==='guided'&&!q.answer)continue;
      peaks.push({...q,score:p[i]});
    }
    return peaks.sort((a,b)=>b.score-a.score)[0]??null;
  }
  const api={words,gap,example,Listener,ticks,width,step,assemble,strongest};
  if(typeof module!=='undefined') module.exports=api;
  else root.Knocks=api;
})(globalThis);
