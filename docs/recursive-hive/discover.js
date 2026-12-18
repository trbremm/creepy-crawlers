"use strict";
// This file has no imports. It sees only numeric measurements and eligible inputs.
const Discovery=(()=>{
  const size=12,domain=Array.from({length:size},(_,i)=>i);
  function slot(n){
    if(!Number.isInteger(n)||n<0||n>=size)throw Error("Invalid dial position");
    return n;
  }
  // Small postfix arithmetic language. No source text execution or lookup opcode.
  function run(program,x){
    slot(x);
    if(!Array.isArray(program)||program.length>255)throw Error("Invalid expression size");
    const stack=[];
    for(const t of program){
      if(t==="x"||t===0||t===1)stack.push(t==="x"?x:t);
      else{
        if(stack.length<2 || (t!=="+"&&t!=="*"))throw Error("Invalid operation");
        const b=stack.pop(),a=stack.pop();
        stack.push((t==="+"?a+b:a*b)%size);
      }
    }
    if(stack.length!==1)throw Error("Incomplete expression");
    return stack[0];
  }
  let bank;
  function build(){
    if(bank)return bank;
    const seen=new Set(),rows=[];
    const scratch=new Uint8Array(size);
    function save(key,a,b,op){
      if(seen.has(key))return;
      if(rows.length>=4096)throw Error("Search incomplete");
      const code=a.concat(b,op);
      if(code.length>255)throw Error("Expression too large");
      seen.add(key);
      rows.push({id:rows.length,values:scratch.slice(),code:Object.freeze(code)});
    }
    for(const token of ["x",0,1]){
      const values=domain.map(x=>run([token],x));
      seen.add(values.reduce((s,n)=>s*size+n,0));
      rows.push({id:rows.length,values,code:Object.freeze([token])});
    }
    // Saturate under composition. A base-12 key fits exactly in a JS integer.
    // Commutative operators require only the lower triangle, including its diagonal.
    for(let i=0;i<rows.length;i++){
      const a=rows[i];
      for(let j=0;j<=i;j++){
        const b=rows[j];
        let key=0;
        for(let k=0;k<size;k++){
          scratch[k]=(a.values[k]+b.values[k])%size;
          key=key*size+scratch[k];
        }
        save(key,a.code,b.code,"+");
        key=0;
        for(let k=0;k<size;k++){
          scratch[k]=(a.values[k]*b.values[k])%size;
          key=key*size+scratch[k];
        }
        save(key,a.code,b.code,"*");
      }
    }
    bank=rows;
    return bank;
  }
  function infer(pairs,available=domain){
    return filter(build(),pairs,available);
  }
  // Internal checkpoint, tied to this exact bank ordering. No observed pairs.
  function resume(state,pairs=[]){
    const bank=build();
    if(!Array.isArray(state)||state.length<1||state.length>bank.length+1||
       state.some((v,i)=>!Number.isInteger(v)||v<0||(i===0?v>=4096:v>=bank.length||(i>1&&v<=state[i-1]))))
      throw Error("Invalid bank addresses");
    return filter(state.slice(1).map(i=>bank[i]),pairs,domain.filter(x=>state[0]&(1<<x)));
  }
  function filter(rows,pairs,available){
    if(!Array.isArray(pairs)||pairs.length>64||!Array.isArray(available)||available.length>size)
      throw Error("Observation budget exceeded");
    const data=pairs.map(pair=>{
      if(!Array.isArray(pair)||pair.length!==2)throw Error("Expected two positions");
      return [slot(pair[0]),slot(pair[1])];
    });
    const allowed=new Set(available.map(slot));
    const total=build().length;
    for(const [x,y] of data) rows=rows.filter(r=>r.values[x]===y);
    const count=rows.length;
    let ask=null,worst=count;
    const options=domain.map(x=>{
      const bins=Array(size).fill(0);
      for(const row of rows)bins[row.values[x]]++;
      const largest=Math.max(...bins);
      if(allowed.has(x)&&largest<worst){ask=x;worst=largest;}
      return domain.filter(y=>bins[y]>0);
    });
    const state=[available.reduce((m,x)=>m|(1<<x),0),...rows.map(r=>r.id)];
    return {total,count,state,status:count===1?"resolved":!count?"conflict":ask===null?"ambiguous":"ask",
      ask,worst,options,program:count===1?rows[0].code:null};
  }
  return Object.freeze({run,infer,resume});
})();
if(typeof module!=="undefined")module.exports=Discovery;
