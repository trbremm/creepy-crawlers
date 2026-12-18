"use strict";
// A bounded reference language. Parse to operations, never to executable text.
const Garden = (() => {
  const clean=s=>s.normalize("NFKC").toLowerCase().trim().replace(/\s+/g," ");
  const ordinals="first second third fourth fifth sixth seventh eighth".split(" ");
  const names=/^[a-z]{2,24}$/;
  function reference(text) {
    const sense=text.match(/^the ([a-z]+) one$/);
    if(sense) return {name:"feels "+sense[1],scale:1,angle:0,mirror:false};
    const words=text.replace(/^(?:a|an|the) /,"").split(" ");
    const name=words.pop();
    if(!names.test(name)) throw Error("Use one word for a pattern name.");
    const ref={name,mirror:false,scale:1,angle:0};
    for(const word of words){
      if(word==="mirrored") ref.mirror=!ref.mirror;
      else if(word==="small") ref.scale*=.68;
      else if(word==="large") ref.scale*=1.13;
      else if(word==="tilted") ref.angle+=Math.PI/10;
      else if(Object.hasOwn(paints,word)) ref.paint=word;
      else throw Error("Which pattern do you mean by “"+text+"”?");
    }
    return ref;
  }
  function expression(text){
    const members=text.split(/ beside | next to /);
    if(members.length>1) return {row:members.map(expression)};
    const joint=text.match(/^(.+?) with ((?:a|an|the) .+) at (?:its|the) (tip|base)$/);
    if(joint) return {support:expression(joint[1]),child:expression(joint[2]),anchor:joint[3]};
    if(forms.test(text)){
      const plan=describe(text);
      if(!plan || plan.scene.length!==1 || plan.mode!=="paper" || plan.sun!==225)
        throw Error("Describe one plain shape per name.");
      return {shape:plan.scene[0]};
    }
    return reference(text);
  }
  function parse(text){
    if(text.length>2400) throw Error("Keep this study under 2400 characters.");
    const lines=clean(text).split(/[.\n]+/).map(s=>s.trim()).filter(Boolean);
    if(lines.length>24) throw Error("Use at most 24 sentences.");
    return lines.map(line=>{
      if(line==="wait") return {line,wait:true};
      const sense=line.match(/^(?:a |an |the )?([a-z]+) feels ([a-z]+)$/);
      if(sense) return {line,id:"feels "+sense[2],expr:reference(sense[1])};
      const def=line.match(/^(?:a |an |the )?([a-z]+) is (.+)$/);
      if(def){
        if(!names.test(def[1]) || forms.test(def[1])) throw Error("Choose a new name instead of a shape word.");
        return {line,id:def[1],expr:expression(def[2])};
      }
      const draw=line.match(/^(?:draw|sketch|show) (.+)$/);
      if(draw) return {line,draw:expression(draw[1])};
      const edit=line.match(/^(?:make|give) the ([a-z]+) ([a-z]+) (.+)$/);
      if(!edit || !ordinals.includes(edit[1])) throw Error("I need a definition, a drawing or an edit. Check “"+line+"”.");
      const action=edit[3], qty=action.match(/^(\d+) ([a-z]+)$/);
      if(!Object.hasOwn(paints,action) && !(qty && +qty[1]>=1 && +qty[1]<=48))
        throw Error("Give a colour or a count from 1 to 48 and a mark name.");
      return {line,edit:edit[2],index:ordinals.indexOf(edit[1]),action,qty};
    });
  }
  function compile(steps,capacity){
    const defs=new Map(), edits=[], history=[];
    let request;
    for(const [i,s] of steps.entries()){
      const slots=capacity[i];
      while(defs.size>slots) defs.delete(Array.from(defs.keys()).pop());
      if(s.id){
        if(defs.has(s.id)) throw Error("Two definitions of "+s.id+". Edit the original sentence.");
        if(defs.size>=slots) throw Error("No room for "+s.id+" at sentence "+(i+1)+" ("+slots+" slots).");
        defs.set(s.id,s.expr);
      }else if(s.draw){
        if(request) throw Error("Use one Draw sentence.");
        request=s.draw;
      }else if(s.edit) edits.push(s);
      history.push({slots,kept:[...defs.keys()]});
    }
    if(!request) throw Error("What should I draw?");
    let visits=0;
    function expand(e,path=[]){
      if(++visits>128 || path.length>12) throw Error("Try a smaller composition.");
      if(e.shape) return [{scene:[structuredClone(e.shape)],scale:1,angle:0,mirror:false,labels:[]}];
      if(e.row) return e.row.flatMap(r=>expand(r,path));
      if(e.support){
        const body=expand(e.support,path),top=expand(e.child,path);
        if(body.length!==1 || top.length!==1 || top[0].scene.length!==1 ||
           top[0].angle || top[0].mirror || top[0].scale!==1)
          throw Error("Attach one plain named shape to one support.");
        const part=top[0].scene[0];
        part.anchor=e.anchor;
        body[0].scene.push(part);
        return body;
      }
      if(path.includes(e.name)) throw Error("Circular definition of "+e.name+".");
      if(!defs.has(e.name)) throw Error("What is "+e.name+"? I have no active definition.");
      let items=expand(defs.get(e.name),path.concat(e.name));
      if(e.mirror) items.reverse();
      for(const item of items){
        item.labels.unshift(e.name);
        item.mirror=item.mirror!==e.mirror;
        item.angle=(e.mirror?-item.angle:item.angle)+e.angle;
        item.scale*=e.scale;
        if(e.paint) item.scene[0].paint=e.paint;
        (item.scene[0].names??=[]).push(e.name);
      }
      return items;
    }
    const items=expand(request);
    if(items.length>8) throw Error("Draw up to eight motifs.");
    for(const edit of edits){
      const shape=items.flatMap(t=>t.scene).filter(s=>s.names?.includes(edit.edit))[edit.index];
      if(!shape) throw Error("I can't find that occurrence of "+edit.edit+".");
      if(edit.qty){
        const marks=shape.marks.filter(m=>m.name===edit.qty[2]);
        if(marks.length!==1) throw Error("Specify a single existing mark group.");
        marks[0].count=+edit.qty[1];
      }else shape.paint=edit.action;
    }
    return {items,history};
  }
  // Make a draft on transparent paper, measure actual ink, then redraw
  // with a smaller local transform only when the proposed box overflows.
  function fit(item,slot,scale){
    const sheet=document.createElement("canvas");
    sheet.width=sheet.height=640;
    const c=sheet.getContext("2d",{willReadFrequently:true});
    c.translate(320,320);
    c.rotate(item.angle);
    c.scale(item.mirror?-.32:.32,.32);
    c.translate(-600,-390);
    drawDescription(item,c,0,225,[]);
    const data=c.getImageData(0,0,640,640).data;
    let dx=0,dy=0;
    for(let i=3;i<data.length;i+=4) if(data[i]){
      const p=i>>2;
      dx=Math.max(dx,Math.abs(p%640-320));
      dy=Math.max(dy,Math.abs(Math.floor(p/640)-320));
    }
    if(dx>=319 || dy>=319) throw Error("The draft exceeds the measuring sheet.");
    return Math.min(scale,(slot/2-9)*.32/(dx+2),354*.32/(dy+2));
  }
  function render(canvas,plan,feedback=true){
    const w=1200,h=780,board=canvas.getContext("2d"),p=Pyro.kit(board);
    p.ground(w,h);
    const slot=1080/plan.items.length;
    return plan.items.map((item,i)=>{
      if(!item) return null;
      const x=60+slot*(i+.5),y=390;
      const proposed=Math.min(.94,slot/495)*item.scale;
      const scale=feedback?fit(item,slot,proposed):proposed;
      const layer=document.createElement("canvas");
      layer.width=w;layer.height=h;
      const ctx=layer.getContext("2d",{willReadFrequently:true});
      ctx.save();
      ctx.translate(x,y);
      ctx.rotate(item.angle);
      ctx.scale(item.mirror?-scale:scale,scale);
      ctx.translate(-600,-390);
      const points=[],matrix=ctx.getTransform();
      const world=([a,b])=>{const q=matrix.transformPoint({x:a,y:b});return [q.x,q.y];};
      const result=drawDescription(item,ctx,0,225,points);
      ctx.restore();
      board.drawImage(layer,0,0);
      return {proposed,scale,frame:[matrix.a,matrix.b,matrix.c,matrix.d,matrix.e,matrix.f],
        pins:result.pins.map(([kind,a,b])=>[kind,...world([a,b])]),
        joints:points.map(o=>({origin:world(o.origin),tip:world(o.tip),base:world(o.base)}))};
    });
  }
  return {parse,compile,render};
})();
