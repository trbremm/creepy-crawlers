<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
*{box-sizing:border-box}
body{margin:0;color:#242f2a;background:#f6f2e8;font:16px/1.5 system-ui,sans-serif}
main,header>div{max-width:1180px;padding:24px;margin:auto}
header{background:#193b35;color:#fff9e8;border-bottom:5px solid #b87d45}
header a{color:#ffda9e;text-underline-offset:4px}
h1,h2,h3{font-family:Georgia,serif;font-weight:normal;margin:0}
h1{font-size:clamp(34px,6vw,60px);line-height:1.15;letter-spacing:-.03em}
h2{font-size:30px}
.top,.tools,.heading,.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.top{margin-bottom:20px;font-size:14px}
.tag,small{font:600 12px/1.6 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.08em}
header p{margin:6px 0;color:#c6ddd1}
#stats{display:flex;flex-wrap:wrap;gap:14px 28px}
#stats span{color:#c6ddd1;font-size:14px}
#stats b{font:30px Georgia,serif;display:block;color:white}
.tools{margin:0 0 24px}
input,select,button{font:inherit;color:inherit;border:1px solid #c9c4b4;background:#fffdf6;border-radius:6px;padding:10px 12px}
input{width:100%;min-width:0}
.tools label:first-child{flex:1;min-width:210px}
.tools label{display:grid;gap:5px;font-weight:600;font-size:14px}
input,select{font-weight:400;font-size:16px}
button,summary,select{cursor:pointer}
button:hover,summary:hover{background:#eee9d9}
:focus-visible{outline:3px solid #cf7928;outline-offset:3px}
.layout{display:grid;grid-template-columns:270px minmax(0,1fr);gap:32px}
nav{display:grid;gap:5px;align-content:start}
nav button{display:flex;align-items:center;justify-content:space-between;text-align:left;background:transparent;border-color:transparent;font-size:15px}
nav button[aria-pressed=true]{background:#205746;color:white}
nav b{font-size:13px;font-variant-numeric:tabular-nums}
.heading{margin-bottom:12px}
#count,.muted,footer{font-size:14px;color:#535d52}
article{border:1px solid #d5cfbd;border-radius:9px;margin-bottom:16px;background:#fffcf4;overflow:hidden}
article>.row{padding:16px 18px;border-bottom:2px solid #b68b5c}
h3{font-size:22px}
small{color:#6e5436}
details+details{border-top:1px solid #e6e1d4}
summary{padding:10px 18px}
summary::marker{color:#8e724a}
code,pre{font:14px/1.6 ui-monospace,Consolas,monospace;overflow-wrap:anywhere;white-space:pre-wrap}
summary code{font-weight:bold}
.badge{font-size:12px;border-radius:4px;background:#e9e9e2;padding:3px 8px;float:right;margin-left:6px}
.ready{background:#d6ecdd;color:#145035}
.held,.missing{background:#f9dfcb;color:#843c19}
.info{padding:2px 18px 16px;background:#f7f5ea;overflow-wrap:anywhere;font-size:14px}
.info p{margin:8px 0}
pre{margin:8px 0}
footer{padding:18px 0;border-top:1px solid #c9c4b4}
#clear{padding:6px 10px;font-size:14px}
.made{background:#e4ece8;color:#1d4a3e}
.made.compiled{background:#e3e6f1;color:#2c3a6b}
.made.tensor,.made.language-model{background:#f3e6c6;color:#6b4a10}
.made.geometry{background:#ece6f0;color:#4e3266}
.made.hand-rule,.made.undeclared{background:#f9dfcb;color:#843c19}
#beyond{margin-top:28px}
#beyond table{border-collapse:collapse;width:100%;margin:8px 0 22px;background:#fffcf4;font-size:14px}
#beyond th,#beyond td{border:1px solid #d5cfbd;padding:7px 10px;text-align:left;vertical-align:top}
#beyond th{background:#efe9d8;font-weight:600}
#beyond h3{margin-top:14px}
#beyond .badge{float:none;margin:0}
@media(max-width:800px){.layout{grid-template-columns:1fr;gap:18px}nav{grid-template-columns:1fr 1fr}nav button{background:#ebe7d8;font-size:14px;padding:7px;gap:5px}main,header>div{padding:16px}.tools label{flex-grow:1}.tools label:first-child{flex-basis:100%}.tools select{width:100%}summary{padding:10px}summary code{font-size:12px}#stats b{display:inline;font-size:22px;margin-right:5px}#stats{gap:8px 16px}}
</style>
<link rel="stylesheet" href="../../style/site.css">
<script src="../../style/site.js" defer></script>
<header><div>
<div class="top"><span class="tag">Creepy Crawlers &nbsp; / &nbsp; Parts library</span><a href="../index.html">Browse the original shelves ↗</a></div>
<div class="row"><div><h1>@@AG:fields:h1@@</h1><p>@@AG:fields:p@@</p></div><div id="stats"></div></div>
</div></header>
<main>
<div class="tools">
<label>@@AG:fields:label@@<input type="search" id="query" placeholder="Try fear, steer, gate_rest or a checkpoint name"></label>
<label>@@AG:fields:label-2@@<select id="status"><option value="">@@AG:fields:option@@</option><option value="ready">@@AG:fields:option-2@@</option><option value="experimental">@@AG:fields:option-3@@</option><option value="held">@@AG:fields:option-4@@</option><option value="missing">@@AG:fields:option-5@@</option></select></label>
<label>@@AG:fields:label-3@@<select id="made"><option value="">@@AG:fields:option-6@@</option></select></label>
<label>@@AG:fields:label-4@@<select id="kind"><option value="">@@AG:fields:option-7@@</option></select></label>
<label>@@AG:fields:label-5@@<select id="port"><option value="">@@AG:fields:option-8@@</option><option value="yes">@@AG:fields:option-9@@</option><option value="no">@@AG:fields:option-10@@</option></select></label>
</div>
<div class="layout">
<aside><nav aria-label="Capability shelves" id="shelves"></nav>
<p class="muted">@@AG:fields:p-2@@</p>
<button id="clear">@@AG:fields:button@@</button>
</aside>
<section><div class="heading"><h2 id="title">@@AG:fields:h2@@</h2><span id="count" aria-live="polite"></span></div><div id="list"></div></section>
</div>
<section id="beyond">
<h2>@@AG:fields:h2-2@@</h2>
<p class="muted">@@AG:fields:p-3@@ <b>volume</b> parts count toward a claim that a creature is built from volumes. A compiled board is the same frozen volumes run as a tensor schedule. Anything else must declare its type (<code>made_of</code> in its metadata) and stays visible here. Links tell whether a volume's metadata records the density-averaged rule; "not recorded" means the record is silent, not that the links sum.</p>
<table id="legend"><thead><tr><th>Tag</th><th>Meaning</th><th>Library checkpoints</th></tr></thead><tbody></tbody></table>
<h3>@@AG:fields:h3@@</h3>
<table id="outside"><thead><tr><th>Entry</th><th>Made of</th><th>Job</th><th>Where</th></tr></thead><tbody></tbody></table>
<h3>@@AG:fields:h3-2@@</h3>
<table id="boards"><thead><tr><th>Board</th><th>Kernels (frozen volumes)</th><th>Nodes by type</th><th>Volume nodes</th></tr></thead><tbody></tbody></table>
<h3 id="door">@@AG:fields:h3-3@@</h3>
<p class="muted">@@AG:fields:p-4@@ <code>python -m volumes.door</code> prints it and every board build lists the parts it would stop. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/volumes/PLAN_ir.md">The plan</a> fills the metadata first, then teaches the compiler one generic kernel for strip cells (about 50 of the 93), and only then asks whether the door becomes a gate.</p>
</section>
<footer>Read-only index of <code>library/parts</code>, <code>volumes/boards</code> and the declared entries in <code>volumes/shelves.py</code>. Paths start at the project root. To refresh after adding a part, run <code>python -m volumes.shelves --build</code>.</footer>
</main>
<script src="shelves.js"></script>
<script>
const $=id=>document.getElementById(id);
const {parts,shelves,made_of:madeOf,outside,boards}=FRANKENSTEIN;
const slug=t=>t.replace(/ /g,"-");
const statusNames={ready:"Ready",held:"Held",experimental:"Experimental",missing:"Missing weights"};
const order=Object.keys(statusNames);
function el(parent,tag,text,cls){
 const node=document.createElement(tag);
 if(text!=null) node.textContent=text;
 if(cls) node.className=cls;
 parent.append(node); return node;
}
for(const [n,name] of [[Object.keys(shelves).length,"Shelves"],[new Set(parts.map(p=>p.job)).size,"Jobs"],[parts.length,"Checkpoints"],[parts.filter(p=>p.status==="ready").length,"Ready"],[parts.filter(p=>p.made_of==="volume").length,"Volumes"]]){
 const item=el($("stats"),"span"); el(item,"b",n); item.append(name);
}
for(const k of [...new Set(parts.map(p=>p.kind))].sort()) $("kind").add(new Option(k,k));
for(const k of Object.keys(madeOf)) $("made").add(new Option(k,k));
for(const [k,text] of Object.entries(madeOf)){
 const tr=el($("legend").tBodies[0],"tr"); el(el(tr,"td"),"span",k,"badge made "+slug(k)); el(tr,"td",text);
 const mine=parts.filter(p=>p.made_of===k),links={};
 for(const p of mine) if(p.links) links[p.links]=(links[p.links]||0)+1;
 el(tr,"td",mine.length+(Object.keys(links).length?" (links: "+Object.entries(links).map(([l,n])=>n+" "+l).join(", ")+")":""));
}
for(const o of outside){
 const tr=el($("outside").tBodies[0],"tr"); el(el(tr,"td"),"b",o.id); el(el(tr,"td"),"span",o.made_of,"badge made "+slug(o.made_of));
 el(tr,"td",o.label+" · "+o.note); el(el(tr,"td"),"code",o.where);
}
for(const b of boards){
 const tr=el($("boards").tBodies[0],"tr"); el(el(tr,"td"),"code",b.where); el(tr,"td",b.kernels.join(", "));
 el(tr,"td",Object.entries(b.nodes).map(([k,n])=>n+" "+k).join(", ")); el(tr,"td",b.volume_share);
}
let selected="";
const menu={"":"All shelves",...shelves};
for(const [key,name] of Object.entries(menu)){
 const button=el($("shelves"),"button",name);
 button.dataset.shelf=key; el(button,"b");
 button.onclick=()=>{selected=key;render()};
}
function render(){
 const q=$("query").value.trim().toLowerCase();
 const found=parts.filter(p=>(!$("status").value||p.status===$("status").value)&&
   (!$("kind").value||p.kind===$("kind").value)&&
   (!$("made").value||p.made_of===$("made").value)&&
   (!$("port").value||Boolean(p.port)===($("port").value==="yes"))&&
   [p.id,p.job,p.kind,p.made_of,p.label,JSON.stringify(p.port)].join(" ").toLowerCase().includes(q));
 for(const btn of $("shelves").children){
  const k=btn.dataset.shelf;
  btn.setAttribute("aria-pressed",String(k===selected));
  btn.lastChild.textContent=found.filter(p=>!k||p.shelf===k).length;
 }
 const visible=found.filter(p=>!selected||p.shelf===selected);
 $("title").textContent=menu[selected];
 $("count").textContent=visible.length+" checkpoint"+(visible.length===1?"":"s");
 const list=$("list");list.replaceChildren();
 if(!visible.length) el(list,"p","No matches here. Choose another shelf or reset the filters.");
 for(const key of Object.keys(shelves)){
  const group=visible.filter(p=>p.shelf===key);
  for(const job of [...new Set(group.map(p=>p.job))].sort()){
   const rows=group.filter(p=>p.job===job).sort((a,b)=>order.indexOf(a.status)-order.indexOf(b.status));
   const card=el(list,"article"),head=el(card,"div",null,"row"),caption=el(head,"div");
   el(caption,"small",shelves[key]); el(caption,"h3",rows[0].label);
   el(head,"span",rows.filter(r=>r.status==="ready").length+" of "+rows.length+" ready","muted");
   for(const p of rows){
    const detail=el(card,"details"),summary=el(detail,"summary");
    el(summary,"span",statusNames[p.status],"badge "+p.status);
    el(summary,"span",p.made_of,"badge made "+slug(p.made_of));
    el(summary,"code",p.id);
    const info=el(detail,"div",null,"info");
    el(info,"p",[p.kind,p.field?"continuous field":"",p.seed==null?"":"Seed "+p.seed].filter(Boolean).join(" · "));
    el(info,"p","Made of "+p.made_of+(p.links?" · links "+p.links:""));
    if(p.hand_inputs.length) el(info,"p","Leans on handwritten scaffolds for: "+p.hand_inputs.join(", "));
    if(p.declared&&p.declared!==p.id) el(info,"p","Metadata name differs from filename · "+p.declared);
    if(p.held) el(info,"p","On hold · "+p.held);
    el(info,"b","Port"); el(info,"pre",p.port?JSON.stringify(p.port,null,2):"No port recorded. Review before wiring.");
    el(info,"b","School criterion"); el(info,"p",p.bar||"No criterion recorded.");
    el(info,"b","Project files"); el(info,"pre",p.metadata+"\n"+(p.weights||"Missing weights"));
   }
  }
 }
}
$("query").oninput=render; $("status").onchange=render; $("kind").onchange=render; $("made").onchange=render; $("port").onchange=render;
$("clear").onclick=()=>{selected="";for(const id of ["query","status","made","kind","port"]) $(id).value="";render()};
render();
</script>
</html>
