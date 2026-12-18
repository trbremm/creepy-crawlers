// The studio owns the specimen, viewing window and decorative body.
// Only an intact source and the visible rows enter the artists.
window.addEventListener("DOMContentLoaded",()=>{
  const el=id=>document.getElementById(id);
  const {board,memory,pictures,branches}=JSON.parse(el("trial-data").textContent).data;
  const canvas=el("trial"), ctx=canvas.getContext("2d"), kit=Pyro.kit(ctx);
  function field(title,options){
    const label=document.createElement("label"), node=document.createElement("select");
    label.textContent=title;
    options.forEach((v,i)=>node.add(new Option(v,i)));
    label.append(node);el("settings").append(label);
    return node;
  }
  const subject=field("Specimen",["Comet","Reed","Two parts","Four parts","Eight parts"]);
  const order=field("Surviving pattern",["Same order","Turned over"]);
  const span=field("Right wing",["Original length","Double length"]);
  const sight=field("Evidence",["One row","Two rows","Hide all","Show damage only"]);
  const row=field("First row",[]);
  const school=field("Connection",["Both artists","Original pen","Cut joins","Whole only","One split","Two splits"]);
  el("mode").textContent="DaVinci and Escher · seed 11";
  el("instruction").textContent="The left panel is supplied. Gold shows surviving ink. Try Comet row 20, then add a second row. On eight parts try limiting the number of splits. The body is decoration.";
  function chooseRows(){
    const n=subject.selectedIndex;
    row.replaceChildren();
    if(n<2)pictures[Object.keys(pictures)[n]].forEach((_,i)=>row.add(new Option("Row "+(i+1),i)));
    else row.add(new Option("Joint pattern",0));
    row.disabled=n>1;
    sight.options[1].disabled=n>1;
    if(n>1&&sight.selectedIndex===1)sight.selectedIndex=0;
  }
  // Sensor fixture only. Stretch just the visible row, never the missing ink.
  function evidence(r){
    const bits=order.selectedIndex?r.slice().reverse():r.slice();
    return span.selectedIndex?bits.flatMap((v,i)=>i?[bits[i-1]&v,v]:[v]):bits;
  }
  function show(){
    const n=subject.selectedIndex, sel=row.selectedIndex, width=span.selectedIndex;
    const mode=school.selectedIndex, eyes=sight.selectedIndex;
    let frame,seen=[];
    if(n<2){
      const rows=pictures[Object.keys(pictures)[n]].map(line=>Array.from(line,c=>Number(c==="#")));
      const opposite=rows.length-1-sel, other=opposite===sel?0:opposite;
      frame={rows,badge:rows[sel],witness:evidence(rows[sel]),span:16*(width+1)};
      seen=[sel];
      if(eyes===1){
        frame.extra=[[rows[other],evidence(rows[other])]];
        seen.push(other);
      }
    }else frame=structuredClone(branches[(n-2)*4+width*2+order.selectedIndex]);
    if(eyes===2){frame.witness=frame.witness.map(()=>0);seen=[];}
    const cut={tree:mode>=3?mode-3:n<2?0:3,bridge:mode!==1,mute:mode===2?"bridge":""};
    const {plan,ink}=run({board,memory,frames:[frame],cut})[0];
    const visible=eyes!==3;
    const color="#472717",gold="#c27716",rust="#a5411d";
    const unit=Math.min(16,Math.floor(820/(frame.rows[0].length+frame.span+6)));
    const cx=Math.round(450-(frame.span+1-frame.rows[0].length)*unit/2);
    const dy=n<2?15:24;
    const top=Math.floor(245-dy*frame.rows.length/2);
    ctx.reset();kit.ground(900,510,37);
    function rect(x,y,w,h,fill){
      ctx.fillStyle=fill;ctx.fillRect(x,y,w,h);
    }
    function label(str,x,y,size,fill){
      ctx.textAlign="center";ctx.font="bold "+size+"px Georgia";ctx.fillStyle=fill;ctx.fillText(str,x,y);
    }
    label("Supplied",cx-(frame.rows[0].length/2+2)*unit,40,25,color);
    label(!visible?"Surviving ink":plan.choice?"Restored":"Undecided",cx+(frame.span/2+2)*unit,40,25,rust);
    function line(bits,side,y,tone){
      bits.forEach((bit,x)=>{
        if(bit)rect(cx+(side===1?x+2:-x-3)*unit,y,unit,dy,tone);
      });
    }
    frame.rows.forEach((r,i)=>{
      const y=top+dy*i, known=seen.indexOf(i);
      line(r,-1,y,known<0?color:gold);
      if(known>=0)line(known?frame.extra[0][1]:frame.witness,1,y,gold);
      else if(visible)line(ink[i],1,y,rust);
    });
    if(n<2){
      const dot=Math.min(6,Math.floor(unit/2));
      const body=["#.......#",".#.....#.","..#...#..","...#.#...","...###...","..#####..","..##.##..","...###...","..#####..","..#####..","..#####..","...###...","...#.#...","...###...","...###...","...#.#...","...###...","....#...."];
      body.forEach((s,j)=>Array.from(s,(v,i)=>{
        if(v==="#")rect(cx+Math.round((i-4.5)*dot),top+25+j*12,dot,12,color);
      }));
    }else{
      line(frame.badge,-1,top-40,gold);line(frame.witness,1,top-40,gold);
    }
    const leaves=p=>p.children?p.children.flatMap(leaves):[p.choice];
    const parts=leaves(plan);
    const outcome=parts.map(p=>["?","Forward","Reverse","Split"][p]).join("  /  ");
    label(visible?outcome:"The missing rows are hidden",450,475,parts.length>4?17:24,color);
    el("reading").textContent=visible?parts.filter(p=>p===1||p===2).length+" of "+parts.length+
      " regions oriented · "+ink.flat().reduce((a,b)=>a+b,0)+" predicted ink cells":"Only the surviving evidence is shown.";
  }
  el("settings").onchange=e=>{if(e.target===subject)chooseRows();show();};
  el("restore").onclick=()=>{el("settings").reset();chooseRows();show();};
  chooseRows();show();
});
