import {create} from './bolt-value.mjs';
import {tissue} from './voice.mjs';
import {cord} from './compass-cord.mjs';

export function pair(g,practice,cut={},saved){
  const sides=cut.swap?[1,0]:[0,1];
  const brains=sides.map((side,i)=>{
    const body=structuredClone(g.body);
    body.ears.motor.spin*=(cut.copy||cut.parallel)?1:g.orientation[side];
    return create(body,practice[cut.copy||cut.shared?0:side],saved?.brains[i]);
  });
  const bridge=tissue({...g.bridge,ports:[]});
  const spine=g.cord&&cord(g,saved?.cord,cut);
  // Offline only. Drive shadow meshes with factual commands and bids.
  const shadows=cut.audit?['split','still'].map(k=>cord(g,undefined,{...cut,[k]:true})):null;
  const inputs=[...g.ports,...g.ports.map(i=>150+i)],middle=g.ports.map(i=>75+i);
  const s=structuredClone(saved?.state??{gain:[1,1],pending:null,heading:0,
    residual:[[0,0,0],[0,0,0]]});
  // Four mechanical steps bring both impulses to the same five sites.
  // The host never sees the proposals before the joint action is made.
  function meet(rows,gains){
    return bridge.pulse(inputs,rows.flatMap((row,i)=>row.map(x=>gains[i]*x)),middle);
  }
  const winner=row=>['ask','reuse','wait'][row.indexOf(Math.max(...row))];
  function step(sample){
    const turns=brains.map((b,i)=>b.cycle(sample,spine?.read(i),shadows?[undefined,...shadows.map(m=>m.read(i))]:undefined));
    const first=turns.map(t=>t.next());
    if(first[0].done!==first[1].done)throw Error('Decision clocks diverged');
    let vote=null,commands;
    if(!first[0].done){
      const bids=first.map(t=>t.value.drive);
      const rows=bids.map((d,i)=>[...d.map((v,k)=>v+s.residual[i][k]),0,0]);
      const decide=gains=>winner(meet(rows,gains).slice(0,3));
      const joint=decide(s.gain);
      vote={private:first.map(t=>t.value.action),joint,gain:s.gain.slice(),equal:decide([1,1])};
      if(shadows)vote.probes=first[0].value.probes.map((_,k)=>{
        const alt=first.map(t=>t.value.probes[k]);
        const vectors=alt.map(({drive},i)=>[...drive.map((v,j)=>v+s.residual[i][j]),0,0]);
        return {private:alt.map(t=>t.action),joint:winner(meet(vectors,s.gain).slice(0,3))};
      });
      if(cut.rebid){
        // An unexpressed excess can reach the same contact next time.
        // The middle plane feeds back the executed port, never a side ID.
        const port=['ask','reuse','wait'].indexOf(joint);
        vote.without=winner(meet(bids.map(d=>[...d,0,0]),s.gain).slice(0,3));
        s.residual=bids.map((d,i)=>d.map((v,k)=>k===port?0:
          g.retention*s.residual[i][k]+Math.max(0,v-d[port])));
      }
      commands=turns.map(t=>t.next(joint).value);
      if(joint==='ask'){
        const angles=commands.map(c=>c.heading);
        const vectors=angles.map(a=>[0,0,0,Math.cos(a),Math.sin(a)]);
        function bearing(gains){
          const [,,,x,y]=meet(vectors,gains);
          return Math.hypot(x,y)>1e-12?Math.atan2(y,x):s.heading;
        }
        vote.angles=angles;
        vote.equalHeading=bearing([1,1]);
        s.heading=bearing(s.gain);
        s.pending={angles,origin:sample.position.slice()};
      }
    }else commands=first.map(r=>r.value);
    if(sample.reconnected)s.pending=null;
    if(commands[0].mind.action==='observed'&&s.pending){
      const [x,y]=sample.position.map((p,i)=>p-s.pending.origin[i]);
      // A local directional contact only sees projection onto its own bid.
      // The same body produced this observation for both hemispheres.
      if(!cut.fixed)s.pending.angles.forEach((angle,i)=>{
        const alignment=(x*Math.cos(angle)+y*Math.sin(angle))/Math.max(.06,Math.hypot(x,y));
        s.gain[i]+=g.rate*(1+alignment-s.gain[i]);
      });
      s.pending=null;
    }
    if(commands[0].speed!==commands[1].speed)throw Error('Unshared pulse');
    const wave=spine?.advance(commands,first.map(r=>r.done?[0,0,0]:r.value.drive));
    shadows?.forEach(m=>m.advance(commands,first.map(r=>r.done?[0,0,0]:r.value.drive)));
    const out={speed:commands[0].speed,heading:s.heading,vote,wave};
    if(cut.express){
      const [a,b]=commands.map(c=>c.mind);
      // One shared luminous surface. Both hands receive its actual line
      // on acknowledgement, with eligibility retained for their own stroke.
      const mix=k=>a.ink[k].map((v,i)=>Math.round((v+b.ink[k][i])/2));
      const ink={...a.ink,rgb:mix('rgb'),line:mix('line'),color:mix('color')};
      out.mind={...a,ink,vote,wave,other:b,firstInk:a.ink};
    }
    return out;
  }
  return {step,inspect:spine?()=>[...spine.inspect(),...brains.map(b=>b.inspect())]:undefined,save:()=>({state:structuredClone(s),brains:brains.map(b=>b.save()),cord:spine?.save()})};
}
