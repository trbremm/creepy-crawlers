"use strict";
const C=require("../docs/colony/colony.js"), I=require("../docs/colony/inquiry.js");
const assert=require("node:assert/strict"), fs=require("node:fs");
const rows=C.rows(3), unary=C.rows(2).map(b=>[b.join(""),"x"]);
const cast=[{id:"N",gene:"10",online:false},{id:"S",gene:"01"},
            {id:"M",gene:"11"},{id:"K",gene:"10"},{id:"T",gene:"10"}];
const menus=[rows,rows.slice().reverse(),rows.map((_,i)=>rows[i^1])];
const vector=tree=>rows.map(b=>C.read(tree,b)).join("");
function* orders(a){
  if(!a.length) yield [];
  for(const p of a) for(const tail of orders(a.filter(x=>x!==p))) yield [p,...tail];
}
// Local forecasts use neither provider bodies nor the environment's target.
function predict(g,row,source,sink){
  return C.read([sink,[g[0],source],"z"],row);
}
function divides(models,row,source,sink){
  return Number(new Set(models.map(g=>predict(g,row,source,sink))).size>1);
}
// Experience on identity and constant-zero devices. One paid test after a
// possible free archive entry. Reward reduction in surviving predictions,
// less a call fee. A closed gate earns zero. Illegal requests lose the fee.
function develop(){
  const ledger=Array(8).fill(0), episodes=[];
  for(const actual of unary.slice(0,2)) for(const archived of [0,1])
    for(const row of [rows[0],rows[1]]) for(const allowed of [0,1]){
      const [source,sink]=C.anatomy[0];
      const past=predict(actual,rows[0],source,sink);
      const pool=unary.filter(g=>!archived||predict(g,rows[0],source,sink)===past);
      const pins=[1-archived,I.sensitive(sink,row[2]),allowed];
      const session=C.session([{id:"local",gene:actual}]);
      let left=pool.length;
      if(allowed){
        const y=session.ask("local",[C.read(source,row)]).output | row[2];
        left=pool.filter(g=>predict(g,row,source,sink)===y).length;
      }
      const net=pool.length-left-1;
      ledger[parseInt(pins.join(""),2)]+=net;
      episodes.push({pins,net,calls:session.cost});
    }
  return {episodes,ledger,tree:[ledger.map(n=>Number(n>0)).join(""),"x","y","z"]};
}
function trial({policy="grown",providers=cast,menu=rows,scale=1,cap=2,budget=32,
                tree=I.gene,random=0,initial=rows[0],demo=[],help=false,body=C.anatomy[scale-1]}={}){
  const [source,sink]=body, world=C.world(scale,body);
  const channel=C.session(providers,{budget}),trace=[];
  let overhead=0,delivery=null;
  function end(status,id=null){
    // Export only after commitment. Never used to choose.
    const g=id&&providers.find(p=>p.id===id).gene;
    const board=id&&world.join([g,source]);
    return {status,id,board,vector:id&&vector(board),trace,delivery,calls:channel.cost,overhead};
  }
  for(const {id} of channel.offers){
    let models=unary,seen=[],raw=[],tried=[],failed=false;
    for(let i=0;i<cap&&seen.length<2;i++){
      let row=initial;
      if(i||!initial){
        if(policy==="repeat") row=initial;
        else if(policy==="original") row=world.tests[i];
        else if(policy==="demo") row=demo[i];
        else if(policy==="random") row=menu[Math.floor(random/8**(i-1))%menu.length];
        else if(policy==="enumerate") row=menu.find(r=>!tried.includes(r.join("")));
        else if(policy==="novel") row=menu.find(r=>!raw.includes(C.read(source,r)));
        else if(policy==="rivals") row=menu.find(r=>divides(models,r,source,sink));
        else {
          const decision=I.choose(tree,menu,seen,sink,source,help);
          overhead+=decision.calls;
          row=menu[decision.index];
        }
      }
      if(!row||!menu.some(r=>r.join("")===row.join(""))) break;
      const t=world.sense(row),r=channel.ask(id,t.wire);
      const event={id,row:row.join(""),wire:t.wire[0],reply:r.output,status:r.status};
      trace.push(event);
      if(r.status==="budget") return end("budget");
      if(!channel.valid(r)){failed=true;break}
      const y=t.consume(r.output);
      models=models.filter(g=>predict(g,row,source,sink)===y);
      if(I.sensitive(sink,row[2])&&!seen.includes(event.wire)) seen.push(event.wire);
      raw.push(event.wire);tried.push(event.row);
      Object.assign(event,{y,pass:t.accept(r.output),models:models.map(g=>g[0]),seen:[...seen]});
      if(!event.pass){failed=true;break}
    }
    if(failed) continue;
    if(seen.length!==2) continue;
    const here=world.sense(initial||menu[0]),live=channel.ask(id,here.wire);
    delivery={row:initial||menu[0],wire:here.wire,reply:live.output,status:live.status};
    if(!channel.valid(live)) return end(live.status);
    if(here.accept(live.output)) return end("bound",id);
  }
  return end("unresolved");
}
function compare(tree){
  const out={};
  for(const policy of ["repeat","original","random","enumerate","novel","rivals","grown","acquired"]){
    out[policy]=menus.map(menu=>{
      const counts={};
      for(const providers of orders(cast)) for(let random=0;random<(policy==="random"?8:1);random++){
        const r=trial({policy,providers,menu,random,tree:policy==="acquired"?tree:I.gene});
        const key=[r.vector||"-",r.calls].join("/");
        counts[key]=(counts[key]||0)+1;
      }
      return counts;
    });
  }
  return out;
}
function main(){
  const development=develop(),tree=development.tree;
  const odd=trial({policy:"novel",menu:menus[2]});
  delete odd.delivery; // archived before delivery tracing
  const data={odd,development,comparison:compare(tree),normal:trial(),help:trial({help:true}),
    exhaustive:trial({policy:"enumerate",cap:8}),short:trial({budget:6}),
    masked:trial({menu:rows.filter(r=>r[2]),initial:null}),
    impossible:trial({menu:rows.filter(([x,y])=>x===y)}),
    noSeed:menus.map(menu=>trial({initial:null,menu})),
    unfamiliar:trial({providers:[{id:"u",gene:"00"},{id:"v",gene:"10"}]})};
  const scan=[];
  for(let subset=0;subset<256;subset++){
    const menu=rows.filter((_,i)=>subset>>i&1);
    const r=trial({providers:cast.slice(2,4),initial:null,menu});
    scan.push(r.vector||"-");
  }
  data.subsets=scan;
  data.flips=rows.map(row=>cast.slice(2,4).map(({gene})=>{
    const t=C.world(1).sense(row),raw=C.read([gene,"x"],t.wire);
    return [raw,t.consume(raw),t.accept(raw)];
  }));
  const genome={tree,organ:I.organ(tree,...C.anatomy[0].slice(0,2)),board:data.normal.board};
  assert.deepEqual(tree,I.gene);
  fs.writeFileSync(__dirname+"/scientist.json",JSON.stringify(genome,null,2)+"\n");
  console.log(JSON.stringify(data));
}
if(require.main===module) main();
module.exports={trial,rows,cast,menus,develop,vector};
