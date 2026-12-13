// A framed, advisory vocabulary. Input is pulse times, never motor commands.
(function(root){
  const gaps={S:.25,M:.60,L:1.20};
  const words={SS:'here',LL:'stop',MM:'again',SL:'me'};
  function read(ps,mode='word'){
    if(!['word','letter'].includes(mode)) throw RangeError('Choose letter or word');
    if(ps.length!==(mode==='word'?3:2) || !ps.every(Number.isFinite)) return null;
    let code='';
    for(let i=1;i<ps.length;i++){
      const interval=ps[i]-ps[i-1];
      const match=Object.keys(gaps).find(k=>Math.abs(gaps[k]-interval)<=.15);
      if(!match) return null;
      code+=match;
    }
    return mode==='letter'?code:(words[code]??null);
  }
  function pair(a,b,mode='word'){
    const first=read(a,mode), second=read(b,mode);
    return first && second && first!==second ? null : first||second;
  }
  // Two separately calibrated accelerometer frames, each starting with quiet.
  function listen(ear,weights,first,second,mode='word'){
    const a=ear.listen(weights,first).pulses,b=ear.listen(weights,second).pulses;
    return {pulses:[a,b],answer:pair(a,b,mode)};
  }
  // A pair inside a three-knock word could be missing its middle tap.
  function possible(ps){
    if(ps.length!==2) return [];
    const gap=ps[1]-ps[0];
    return Object.entries(words).filter(([code])=>{
      const a=gaps[code[0]],b=gaps[code[1]];
      return Math.min(Math.abs(a-gap),Math.abs(b-gap))<=.15 || Math.abs(a+b-gap)<=.20;
    }).map(([,name])=>name);
  }
  function checked(a,b){
    const answer=pair(a,b);
    if(!answer) return null;
    return [a,b].every(p=>p.length!==2 || possible(p).includes(answer))?answer:null;
  }
  const api={gaps,words,read,pair,listen,possible,checked};
  if(typeof module!=='undefined')module.exports=api;
  else root.TapWords=api;
})(globalThis);
