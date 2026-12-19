// Overlapping receptive fields on the current material, with no anatomical root.
// Returned pressure changes rates, never motor targets or pressure amplitudes.
export function cascade(g,s,L,cut){
  const n=g.xyz.length,law=g.material.cascade;
  const {depths,spread,plastic,returnGain}=law;
  const mute=new Set(cut.mute);
  const traces=s.traces??=depths.map(()=>Array(n).fill(0));
  const met=s.meta??=Array(n).fill(0);
  const flux=new Float64Array(n),mass=flux.slice();
  function diffuse(input,reverse){
    flux.fill(0);mass.fill(0);
    for(const bond of s.bonds){
      const a=Math.floor((reverse?bond.b:bond.a)/L);
      const b=Math.floor((reverse?bond.a:bond.b)/L);
      if(a===b)continue;
      const weight=cut.flatMetric?1:bond.gain/(1+Math.abs(bond.bend));
      flux[a]+=weight*input[b];mass[a]+=weight;
    }
    for(const i of s.ids)if(mass[i])input[i]+=spread*(flux[i]/mass[i]-input[i]);
  }
  function tick(){
    const wave=new Float64Array(n);
    for(const i of s.ids){
      for(let k=0;k<L;k++){
        const a=3*(i*L+k),b=3*(i*L+(k+1)%L);
        const x=s.p[a],y=s.p[a+1],u=s.p[b],v=s.p[b+1];
        const scale=.015+Math.hypot(x,y)*Math.hypot(u,v);
        const cos=(x*u+y*v)/scale,sin=(x*v-y*u)/scale;
        // First and second relative phase harmonics at the same address.
        wave[i]+=(cos+(cut.fundamental?0:cos*cos-sin*sin))/L;
      }
    }
    const weights=depths.map((_,j)=>cut.equal?1:1/(j+1));
    const total=weights.reduce((a,b)=>a+b);
    let at=0;
    for(let j=0;j<depths.length;j++){
      while(at<depths[j]){diffuse(wave,false);at++;}
      for(const i of s.ids)traces[j][i]+=plastic/Math.sqrt(depths[j])*(wave[i]-traces[j][i]);
    }
    wave.fill(0);
    for(let j=depths.length-1;j>=0;j--){
      for(const i of s.ids)if(!mute.has(i))wave[i]+=traces[j][i]*weights[j]/total;
      while(at>(depths[j-1]??0)){diffuse(wave,true);at--;}
    }
    for(let j=0;j<s.ids.length;j++){
      const i=s.ids[j],other=s.ids[(j+Math.floor(s.ids.length/2))%s.ids.length];
      met[i]=cut.upOnly?0:Math.tanh(returnGain*wave[cut.scramble?other:i]);
    }
  }
  return {tick,rate:a=>1+met[Math.floor(a/L)]};
}
