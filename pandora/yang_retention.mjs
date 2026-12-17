import {simulate as approach} from './yang_lamp_worlds.mjs';

function measure({rows},mode){
  if(mode==='post'&&!rows[0].hit)throw Error('missing probe contact');
  const lamps=rows.filter(s=>s.write).map(s=>s.blue);
  if(lamps.length!==4)throw Error('lamp cadence');
  const avg=key=>{
    const values=rows.map(s=>s[key]).filter(Number.isFinite);
    if(values.length<rows.length-1)throw Error('missing prediction');
    return values.reduce((a,b)=>a+b,0)/values.length;
  };
  return {peak:Math.max(...lamps),lamps,error:avg('error'),atlas:avg('atlas'),
          cm:rows.at(-1).progress};
}

export function simulate(grow,q){
  return approach(grow,q,({open,first,run,episode,offset})=>{
    const results={};
    function test(label,states,k){
      for(const mode of ['open','post']){
        results[label+'_'+mode]=states.map(s=>measure(run(s,k,mode),mode));
      }
    }
    const pair=[first,open];
    const original=pair.map(x=>x.state);
    test('0',original,offset);
    if(q.probe==='delay'){
      let prev=0, current=pair;
      for(const ticks of [20,60,160]){
        current=current.map(x=>episode(x.state,x.body,offset+prev,ticks-prev,'open'));
        test(String(ticks/10),current.map(x=>x.state),offset+ticks);
        prev=ticks;
      }
    }else if(q.probe==='matched'){
      const shadow=grow(q.board,structuredClone(first.state));
      const ref=episode(open.state,open.body,offset,160,'open',null,
        p=>shadow.sense(p,{eye:true}));
      test('matched16',[shadow.save(),ref.state],offset+160);
    }else if(q.probe==='long'){
      const long=pair.map(x=>episode(x.state,x.body,offset,320,'open'));
      test('32',long.map(x=>x.state),offset+320);
    }else if(q.probe==='rest'){
      const saved=JSON.parse(JSON.stringify(original));
      test('pause',saved,offset);
      test('reconnect',saved.map(s=>({...s,time:null,light:null})),offset%4);
      const still={p:[0,0],v:[0,0],prev:[0,0],roll:[0,0],drive:{speed:0,heading:0}};
      const quiet=saved.map(s=>episode(s,still,offset,60,'rest').state);
      test('quiet6',quiet,offset+60);
    }else if(q.probe==='parts'){
      const [a,b]=original;
      const only=(name,x)=>test(name,[x,b],offset);
      only('aster',{...b,aster:{...b.aster,even:a.aster.even,odd:a.aster.odd}});
      only('atlas',{...b,motionAtlas:{...b.motionAtlas,sites:a.motionAtlas.sites}});
      only('loads',{...b,aster:{...b.aster,fast:a.aster.fast,slow:a.aster.slow,last:a.aster.last},
        motionAtlas:{...b.motionAtlas,last:a.motionAtlas.last}});
      only('field',{...b,bend:a.bend,activity:a.activity});
    }else if(q.probe==='swap'){
      const hybrid=([a,b])=>({...a,aster:{...a.aster,even:b.aster.even,odd:b.aster.odd},
        motionAtlas:{...a.motionAtlas,sites:b.motionAtlas.sites}});
      const swapped=[hybrid(original),hybrid(original.slice().reverse())];
      test('predictorsOnly',[swapped[1],original[1]],offset);
      test('remainingOnly',[swapped[0],original[1]],offset);
    }else throw Error('unknown probe');
    return results;
  });
}
