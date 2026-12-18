// The page never passes a clean target to either pupil.
window.addEventListener("DOMContentLoaded",()=>{
  const el=id=>document.getElementById(id);
  const {board,reader,ink,birth,corner,elbow,samples}=JSON.parse(el("trial-data").textContent).data;
  const canvas=el("trial"), ctx=canvas.getContext("2d"), kit=Pyro.kit(ctx);
  const form=el("settings");
  const names=["Closed","Open top","Open right","Open bottom","Open left"];
  function select(title,options){
    const label=document.createElement("label"), node=document.createElement("select");
    label.textContent=title;
    options.forEach((v,i)=>node.add(new Option(v,i)));
    label.append(node);form.append(label);
    return node;
  }
  const sample=select("Paper",["Wide frame","Stepped frame","Lost corner","Tight turn","Broken tip","Whole frame","Blank"]);
  const tool=select("Repair",["Straight lesson","Corner lesson","Neighbour rule","Motor cut","Before practice"]);
  const cell=select("Edit a cell",Array.from({length:25},(_,i)=> "Row "+(1+Math.floor(i/5))+" · column "+(1+i%5)));
  function button(text,fn){
    const b=document.createElement("button");
    b.type="button";b.className="cc-btn";b.textContent=text;b.onclick=fn;form.append(b);
  }
  let pixels, next;
  el("mode").textContent="Pixel studio · seed 11";
  el("instruction").textContent="Tap the left grid to add or remove ink. Each blank site sees its eight neighbours. Orange marks show new ink. The reader always chooses one of five names, even on a doodle.";
  function show(){
    const mode=["live","bend","rule","cut","birth"][tool.selectedIndex];
    const before=develop(board,reader).look(pixels).action;
    const [result]=run({board:mode==="bend"?corner:board,eyeBoard:board,reader,
      ink:mode==="bend"?elbow:mode==="birth"?birth:ink,frames:[pixels],mode});
    next=result.paper;
    const added=next.filter((v,i)=>v&&!pixels[i]).length;
    ctx.reset();kit.ground(900,510,21);
    ctx.textAlign="center";ctx.fillStyle="#482713";ctx.font="bold 34px Georgia";
    ctx.fillText("Your paper",225,57);ctx.fillText("After one step",675,57);
    for(const [side,grid] of [pixels,next].entries()){
      grid.forEach((bit,i)=>{
        ctx.fillStyle=bit?(pixels[i]?"#532e1c":"#bf4f20"):"#ab72332c";
        ctx.fillRect(58+450*side+68*(i%5),84+68*Math.floor(i/5),62,62);
      });
    }
    ctx.font="bold 29px Georgia";ctx.fillStyle="#512819";
    ctx.fillText(names[before],225,474);ctx.fillText(names[result.guess],675,474);
    el("reading").textContent=names[before]+" → "+names[result.guess]+" · "+added+" new "+(added===1?"pixel":"pixels");
  }
  function reset(){pixels=(samples[sample.selectedIndex]||Array(25).fill(0)).slice();show();}
  function toggle(i){pixels[i]^=1;show();}
  canvas.onclick=e=>{
    const box=canvas.getBoundingClientRect();
    const x=Math.floor(((e.clientX-box.left)*900/box.width-55)/68);
    const y=Math.floor(((e.clientY-box.top)*510/box.height-81)/68);
    if(x>=0&&x<5&&y>=0&&y<5){cell.selectedIndex=5*y+x;toggle(5*y+x);}
  };
  sample.onchange=reset;tool.onchange=show;
  button("Flip cell",()=>toggle(cell.selectedIndex));
  button("Use result as paper",()=>{pixels=next.slice();show();});
  el("restore").onclick=()=>{form.reset();reset();};
  reset();
});
