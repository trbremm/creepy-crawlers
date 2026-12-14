// Ordered finite gate trees, matching basis.language.read with table literals.
(function(root){
"use strict";
const pins="xyzwvq", bit=x=>x===0||x===1;
function rows(n){
  return Array.from({length:2**n},(_,i)=>Array.from({length:n},(_,j)=>(i>>(n-j-1))&1));
}
function read(tree,bits,depth=0){
  if(depth>8) throw Error("depth");
  if(typeof tree==="string" && tree.length===1 && bit(bits[pins.indexOf(tree)]))
    return bits[pins.indexOf(tree)];
  if(!Array.isArray(tree)||tree.length<2||tree.length>4||
     typeof tree[0]!=="string"||tree[0].length!==2**(tree.length-1)||/[^01]/.test(tree[0]))
    throw Error("gate");
  let i=0;
  for(const child of tree.slice(1)) i=2*i+read(child,bits,depth+1);
  return Number(tree[0][i]);
}
function graft(gene,args){
  if(typeof gene==="string") return args[pins.indexOf(gene)];
  return [gene[0],...gene.slice(1).map(c=>graft(c,args))];
}
function session(providers,{price=1,budget=32,limit=32,width=1}={}){
  if(![price,budget,limit,width].every(n=>Number.isInteger(n)&&n>=0&&n<=256)||
     ![1,3].includes(width)||providers.length>24||new Set(providers.map(p=>p.id)).size!==providers.length)
    throw Error("bounds");
  let epoch=0,tick=0,cost=0,closed=false;
  const events=[];
  function log(kind,id,input=[],output=null){
    events.push({epoch,tick,kind,id,input,output,cost});
  }
  return {
    events,log,get cost(){return cost},
    offers:providers.map(({id,offer})=>({id,offer})),
    contract:{observations:width,operation:"evaluate",price,budget,limit,responseTicks:1},
    reset(){if(closed) throw Error("closed");epoch++;tick=cost=0;log("reset",null)},
    close(){closed=true;epoch++;log("close",null)},
    valid(r){return !closed&&r.epoch===epoch&&r.tick===tick&&r.status==="reply"},
    ask(id,input){
      if(closed||input.length!==width||!input.every(bit)) throw Error("request");
      if(cost+price>budget||tick>=limit){
        log("budget",id,input);return {status:"budget"};
      }
      cost+=price;tick++;log("ask",id,input);
      const p=providers.find(p=>p.id===id);
      let output=null,status="decline";
      if(p&&p.online!==false){
        if(p.unsure) status="uncertain";
        else {
          const tree=typeof p.gene==="string"?[p.gene,"x"]:p.gene;
          output=read(tree,input);status="reply";
        }
      }
      log(status,id,input,output);
      return {epoch,tick,status,output};
    }
  };
}
// The host supplies interventions and a one-bit consequence. A never sees z/v.
// An inherited sensor, receiver, comparison and probe schedule. Changes to
// this material affect development. Search order and clock remain host rules.
const anatomy=[
  [["0110","x","y"],"0111",["1001","x","y"],[[0,0,0],[0,1,0]]],
  [["0110","x","w"],"0111",["1001","x","y"],rows(3).map(b=>[...b,0,0])],
  [["1001","x","y"],"0001",["1001","x","y"],[[0,0,1],[0,1,1]]]
];
function world(scale,body=anatomy[scale-1]){
  const nested=scale===2||scale===4;
  const [source,sink,compare,tests]=body, last=scale===4?"q":nested?"v":"z";
  const args=nested?[source,"y","z"]:[source];
  const join=middle=>[sink,middle,last];
  function sense(bits){
    const wire=args.map(a=>read(a,bits));
    const consume=r=>read([sink,"x","y"],[r,bits.at(-1)]);
    const subject=scale===4 ? ((bits[0]!==bits[3])&&!!bits[4]) : bits[0]!==bits[3];
    const goal=Number(nested ? (subject===Boolean(bits[1])||bits[2]||bits.at(-1))
                     : scale===3 ? (bits[0]!==bits[1]&&bits[2]) : (bits[0]===bits[1]||bits[2]));
    const accepts=value=>Boolean(read(compare,[value,goal]));
    return {wire,consume,goal,accepts,accept:r=>accepts(consume(r))};
  }
  return {sense,tests,args,join};
}
function run({bits=[0,0,0],providers=[],price=1,budget=32,limit=32,link=null,
              mode="probe",scale=1,body,tests,adapt=true}={}){
  if(![1,2,3,4].includes(scale)||bits.length!==[0,3,5,3,6][scale]||!bits.every(bit)) throw Error("world");
  const w=world(scale,body), here=w.sense(bits), direct=here.consume(here.wire[0]);
  const s=session(providers,{price,budget,limit,width:w.args.length});
  const done=(value,id=null,genome=null)=>({value,goal:here.goal,link:id,cost:s.cost,events:s.events,genome});
  s.log("direct",null,here.wire,direct);
  if(mode==="off"||(!link&&here.accepts(direct))) return done(direct);
  const candidates=s.offers.filter(p=>mode!=="advert"||p.offer).map(p=>p.id);
  if(link) candidates.unshift(link);
  for(const id of new Set(candidates)){
    const remembered=id===link;
    if(!remembered&&mode==="probe"){
      const probes=tests||w.tests;
      if(probes.length>8) throw Error("probe limit");
      let ok=true;
      for(const row of probes){
        const t=w.sense(row),r=s.ask(id,t.wire);
        if(!s.valid(r)||!t.accept(r.output)){ok=false;break}
      }
      if(!ok) continue;
    }
    const r=s.ask(id,here.wire);
    if(!s.valid(r)){
      if(remembered) s.log("cut",id);
      if(r.status==="budget"||mode==="manual") break;
      continue;
    }
    const value=here.consume(r.output);
    if(remembered&&adapt&&!here.accepts(value)){
      s.log("cut",id);continue;
    }
    // Only the trusted compiler sees the selected provider's portable tree.
    const gene=providers.find(p=>p.id===id).gene;
    const middle=typeof gene==="string"?[gene,...w.args]:graft(gene,w.args);
    s.log("bind",id,here.wire,value);
    return done(value,id,w.join(middle));
  }
  return done(null);
}
const api={run,read,rows,session,world,anatomy};
if(typeof module!=="undefined") module.exports=api;
else root.Colony=api;
})(globalThis);
