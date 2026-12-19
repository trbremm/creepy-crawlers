// Each local circuit predicts its next afferent from its previous inputs.
// All lateral movement through the tree costs one sample per edge.
const {tanh,abs}=Math;
export const empty=()=>({p:0,q:0,error:0,stress:0,forecast:0,x:[0,0,0,0],
  w:[0,0,0,0],bud:null,births:0,losses:0});
export function nest(brain,s){
  const {nest:g,ring}=brain.plasticity,c=brain.cut;
  const field=brain.lobes[0].field;
  const stem=brain.lobes.map((l,i)=>{
    const old=l.tree??=g.layout.map(empty);
    const top=field?.[ring.sectors[i].down]??0;
    const next=g.layout.map(({parent,children,segment:k},j)=>{
      const a=old[j],leaf=k>=0;
      const x=leaf?tanh(s.touch[i][k]+.24*s.speed[i][k]+.25*s.angle[i][k]+(c.cutLocal?0:1.2*(s.odor?.[i].local[k]??0))):
        (old[children[0]].p+old[children[1]].p)*.5;
      const drive=leaf?l.mantle[k][2]:old[children[0]].q-old[children[1]].q;
      const back=parent<0?top:old[parent].q;
      const error=x-a.forecast;
      const stress=.96*a.stress+.04*abs(error);
      const eta=c.freezeNest?0:g.rate*error;
      const w=a.w.map((v,m)=>Math.max(-1,Math.min(1,v+eta*a.x[m])));
      const inputs=[x,drive,back,a.p];
      const p=tanh(.58*a.p-.39*a.q+error+.21*x+(a.bud?.p??0)*.35);
      const q=tanh(.79*a.q+.44*a.p+.28*back);
      let {bud,births,losses}=a;
      if(!bud&&!c.noGrowth&&stress>g.grow){bud={p:0,w:0,last:0};births++}
      else if(bud&&!c.keepBuds&&stress<g.prune){bud=null;losses++}
      else if(bud){
        const h=tanh(.91*bud.p+.3*a.error);
        bud={p:h,w:Math.max(-1,Math.min(1,bud.w+eta*bud.last)),last:h};
      }
      const forecast=tanh(inputs.reduce((v,u,m)=>v+u*w[m],0)+(bud?bud.p*bud.w:0));
      return {p,q,stress,error,forecast,w,x:inputs,bud,births,losses};
    });
    l.tree=next;
    return {root:c.noNest?0:g.gain*old[0].p,
      leaf:old.slice(7).map(v=>c.noNest?0:g.gain*v.q)};
  });
  return {...s,nested:stem};
}
