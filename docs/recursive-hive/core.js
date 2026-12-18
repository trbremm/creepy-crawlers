"use strict";
// Pure description algebra. No IO, evaluation service, plug-in resolution or clocks.
const Hive=(()=>{
  const arithmetic=typeof module!=="undefined"?require("./discover.js"):Discovery;
  const mod=n=>((n%12)+12)%12;
  const fail=m=>{throw new Error(m);};
  const check=(v,m)=>{if(!v)fail(m);};
  const id=s=>typeof s==="string" && /^[a-z][a-z0-9_]{0,30}$/.test(s);
  function keys(x,names) {
    check(x && typeof x==="object" && !Array.isArray(x) &&
      Object.keys(x).length===names.length && names.every(k=>Object.hasOwn(x,k)),"Unexpected fields");
  }
  function num(v){check(Number.isInteger(v)&&v>=0&&v<12,"Expected a position from 0 to 11");}
  function rule(r){
    keys(r,["mode","value"]);
    if(r.mode==="expression"){
      arithmetic.run(r.value,0);
      return r;
    }
    check(["follow","fixed"].includes(r.mode),"Unknown frame");
    num(r.value);
    return r;
  }
  function pos(r,parent,sign=1){
    if(r.mode==="expression")return mod(sign*arithmetic.run(r.value,mod(sign*parent)));
    return r.mode==="fixed"?r.value:mod(parent+sign*r.value);
  }
  const copy=x=>JSON.parse(JSON.stringify(x));
  function freeze(x){
    if(x && typeof x==="object"){
      Object.values(x).forEach(freeze);
      Object.freeze(x);
    }
    return x;
  }
  function compile(d){
    keys(d,["version","revision","unit","root","defs","overrides"]);
    check(d.version===1 && d.unit==="turn/12" && Number.isSafeInteger(d.revision) &&
      d.revision>=0 && d.revision<1000000,"Unsupported revision or unit");
    check(Array.isArray(d.defs)&&d.defs.length<=64 && Array.isArray(d.overrides)&&
      d.overrides.length<=128 && id(d.root),"Bad description");
    const table=new Map(),local=new Map(),used=new Set();
    for(const g of d.defs){
      keys(g,["name","binding","children"]);
      check(id(g.name)&&!table.has(g.name),"Duplicate or invalid definition");
      rule(g.binding);
      check(Array.isArray(g.children)&&g.children.length<=16,"Too many children");
      const ids=new Set();
      for(const e of g.children){
        keys(e,["id","ref","mirror"]);
        check(id(e.id)&&id(e.ref)&&!ids.has(e.id)&&typeof e.mirror==="boolean","Ambiguous child");
        ids.add(e.id);
      }
      table.set(g.name,g);
    }
    for(const o of d.overrides){
      keys(o,["path","binding"]);
      check(typeof o.path==="string"&&o.path.length<512&&!local.has(o.path),"Duplicate override");
      local.set(o.path,rule(o.binding));
    }
    const rows=[];
    function visit(name,path,parent,mirror,stack){
      check(!stack.includes(name),"Cycle");
      check(stack.length<12 && rows.length<128,"Expansion budget exceeded");
      const g=table.get(name);
      check(g,"Unknown definition "+name);
      used.add(name);
      rows.push({name,path,parent,mirror,binding:local.get(path)||g.binding});
      const index=rows.length-1;
      for(const e of g.children)visit(e.ref,path+"/"+e.id,index,e.mirror,stack.concat(name));
    }
    visit(d.root,d.root,-1,false,[]);
    check(used.size===table.size,"Unused definition");
    for(const k of local.keys())check(rows.some(x=>x.path===k),"Unknown override path");
    return freeze(copy(rows));
  }
  function expand(d,turn){
    num(turn);
    const out=[];
    for(const row of compile(d)){
      const p=out[row.parent]||{position:turn,sign:1};
      const sign=(row.binding.mode==="fixed"?1:p.sign)*(row.mirror?-1:1);
      out.push({...row,position:pos(row.binding,p.position,sign),sign});
    }
    return out;
  }
  function edit(d,scope,key,replacement){
    compile(d);
    const next=copy(d);
    if(scope==="source"){
      const g=next.defs.find(x=>x.name===key);
      check(g,"No source");g.binding=copy(rule(replacement));
    }else{
      check(scope==="use","Unknown scope");
      next.overrides=next.overrides.filter(o=>o.path!==key);
      if(replacement!==null) next.overrides.push({path:key,binding:copy(rule(replacement))});
    }
    next.revision++;
    compile(next);
    return freeze(next);
  }
  // Patch events in array order. A tie is observable, never silently re-sorted.
  function timeline(d,start,events){
    check(Array.isArray(events)&&events.length<=128,"Event budget exceeded");
    let turn=start,last=0;
    const history=[{tick:0,turn,rows:expand(d,turn)}];
    for(const e of events){
      check(Number.isSafeInteger(e.tick)&&e.tick>=last,"Unordered event");
      if(e.op==="move"){
        keys(e,["tick","op","delta"]);
        check(Number.isInteger(e.delta)&&Math.abs(e.delta)<=1200,"Invalid displacement");
        turn=mod(turn+e.delta);
      }else{
        keys(e,["tick","op","path"]);check(e.op==="detach","Unknown event");
        const row=expand(d,turn).find(r=>r.path===e.path);
        check(row,"Missing target");d=edit(d,"use",e.path,{mode:"fixed",value:row.position});
      }
      last=e.tick;
      history.push({tick:last,turn,rows:expand(d,turn)});
    }
    return freeze(history);
  }
  // Domain-independent finite hypothesis test. Supply pure predict and equal
  // functions in application code. Only opaque evidence crosses the boundary.
  function investigate({models,examples,probes,predict,equal=Object.is}){
    check(Array.isArray(models)&&models.length>0&&models.length<=128&&
      Array.isArray(examples)&&examples.length<=64&&Array.isArray(probes)&&
      probes.length<=64,"Search budget exceeded");
    const candidates=models.filter(m=>examples.every(({input,observed})=>
      equal(predict(m,input),observed)));
    const ask=probes.find(p=>candidates.length>1&&candidates.slice(1).some(m=>
      !equal(predict(m,p),predict(candidates[0],p))));
    return {status:candidates.length===1?"resolved":!candidates.length?"conflict":
      ask===undefined?"ambiguous":"ask",candidates,ask:ask??null};
  }
  // The reader sees only parent positions, orientation and observable child positions.
  function infer(samples){
    check(Array.isArray(samples)&&samples.length<=64,"Observation budget exceeded");
    const unique=new Map();
    for(const s of samples){
      keys(s,["parent","child","sign"]);num(s.parent);num(s.child);
      check([1,-1].includes(s.sign),"Bad orientation");
      unique.set([s.parent,s.child,s.sign].join("/"),s);
    }
    const evidence=[...unique.values()],models=[];
    for(const mode of ["follow","fixed"]) for(let value=0;value<12;value++)models.push({mode,value});
    const sign=evidence[0]?.sign??1;
    const result=investigate({models,examples:evidence.map(s=>({input:{p:s.parent,sign:s.sign},observed:s.child})),
      probes:Array.from({length:12},(_,p)=>({p,sign})),predict:(m,x)=>pos(m,x.p,x.sign)});
    return freeze(copy({...result,ask:result.ask?.p??null,evidence}));
  }
  // Application code supplies trusted, versioned adapters. Data never supplies functions.
  function engine(adapters){
    const registry=new Map();
    for(const a of adapters){
      check(/^[a-z]+@[1-9]\d*$/.test(a.key)&&!registry.has(a.key)&&
        (typeof a.emit==="function"||typeof a.stream==="function")&&typeof a.read==="function","Invalid adapter");
      registry.set(a.key,Object.freeze({...a}));
    }
    function allowed(key,permissions){
      check(Array.isArray(permissions)&&permissions.includes(key)&&registry.has(key),"Adapter denied");
      return registry.get(key);
    }
    function run(d,turn,key,permissions){
      const a=allowed(key,permissions),rows=expand(d,turn);
      const output=rows.map(({path,position})=>{
        let data="";
        if(a.stream){
          a.stream(position,chunk=>{
            check(typeof chunk==="string" && chunk.length>0 && data.length+chunk.length<=4096,"Output budget exceeded");
            data+=chunk;
          });
        }else data=a.emit(position);
        check(typeof data==="string" && data.length<=4096,"Output budget exceeded");
        return {path,data};
      });
      return freeze(copy({receipt:{description:d,turn,key},output}));
    }
    function replay(record,permissions){
      const {description,turn,key}=record.receipt;
      const fresh=run(description,turn,key,permissions);
      check(JSON.stringify(fresh.output)===JSON.stringify(record.output),"Replay differs");
      return fresh;
    }
    function read(key,raw,permissions){
      check(typeof raw==="string" && raw.length<=4096,"Invalid observation");
      const n=allowed(key,permissions).read(raw);
      num(n);return n;
    }
    return {run,replay,read};
  }
  const follow=value=>({mode:"follow",value});
  const fixed=value=>({mode:"fixed",value});
  const edge=(id,ref,mirror=false)=>({id,ref,mirror});
  function example(){
    return {version:1,revision:0,unit:"turn/12",root:"shield",overrides:[],defs:[
      {name:"shield",binding:follow(0),children:[edge("east","rim"),edge("west","rim",true)]},
      {name:"rim",binding:follow(2),children:[edge("eye","mark")]},
      {name:"mark",binding:follow(1),children:[]}]};
  }
  return {compile,expand,edit,infer,investigate,engine,timeline,example,mod,pos,follow,fixed,edge};
})();
if(typeof module!=="undefined") module.exports=Hive;
