// Shared by the browser and the offline bench. No targets or answer cache.
(() => {
  function create(seed=29, model=globalThis.HighFreeze[seed]) {
    const {nodes,owners,weights}=model;
    function trace(bits,cut=false) {
      const history=new Float64Array(384);
      for(const c of nodes)
        history[c.id]=Math.tanh(c.sense*bits[c.id%9]);
      for(let t=1;t<12;t++) for(const c of nodes) {
        let sum=0;
        for(const e of c.inputs) {
          if(t<e.delay || (cut && owners[c.id]!==owners[e.from])) continue;
          sum+=history[(t-e.delay)*32+e.from]*e.weight;
        }
        history[t*32+c.id]=Math.tanh(c.hold*history[(t-1)*32+c.id]+c.gain*sum);
      }
      let score=0;
      if(weights) {
        score=weights[384];
        for(let i=0;i<384;i++) score+=history[i]*weights[i];
      }
      return {history,score};
    }
    return {nodes,owners,trace,predict:(bits,cut=false)=>+(trace(bits,cut).score>0)};
  }
  globalThis.HighBrain={create};
})();
