/* Static plot of measured cell positions in the body's frame. */
const fs=require('node:fs');
const line=require('./results/genome_foragers.json').lines.find(l=>l.seed===29);
const ink='#492e1e',wood='#fbefd6',faint='#96724f';
let svg='<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="620" viewBox="0 0 1260 620"><rect width="1260" height="620" fill="'+wood+'"/>';
function label(x,y,msg,size=19,color=ink,face='Segoe UI',anchor='middle'){
  svg+='<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+color+'" font-family="'+face+'" text-anchor="'+anchor+'">'+msg+'</text>';
}
function segment(x,y,u,v,w,c,d=''){
  svg+='<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+c+'" stroke-linecap="round" stroke-width="'+w+'" stroke-dasharray="'+(d||'none')+'"/>';
}
function dot(x,y,r,fill,stroke=ink,w=2){
  svg+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+w+'"/>';
}
label(42,54,'A sensor that reaches backward',38,ink,'Georgia','start');
label(1214,50,'LINEAGE 29     /     FIRST TEST RUN',16,faint,'Segoe UI','end');
label(42,91,'The creature faces right in each view. The dotted line separates front from back.',20,ink,'Segoe UI','start');
segment(42,111,1218,111,1,faint);
for(const [i,t] of [16,44,71].entries()){
  const f=line.trace[t], cx=225+i*405,cy=328;
  label(cx,151,'Tick '+t+'    /    '+f.cells.filter(Boolean).length+' cells    /    '+f.meals+' meals',19);
  segment(cx,174,cx,485,1.3,faint,'3 6');
  segment(cx-151,cy,cx+151,cy,1,faint,'2 6');
  segment(cx+139,cy-6,cx+151,cy,2,ink);
  segment(cx+139,cy+6,cx+151,cy,2,ink);
  for(const [j,c] of f.cells.entries()){
    if(!c)continue;
    const [x,y,a,b]=c.tips.map((v,k)=>k%2?cy-v*42:cx+v*42);
    const color=line.best.g[j].weight>0?'#26665c':'#a44a27';
    segment(cx,cy,x,y,8,ink);segment(cx,cy,x,y,4.5,color);
    segment(x,y,a,b,5,color);
    dot(x,y,5,wood,color,2.5);dot(a,b,6,color,ink,1);
  }
  dot(cx,cy,9,ink);dot(cx,cy,3,wood);
}
segment(42,509,1218,509,1,faint);
dot(52,543,5,wood);label(68,550,'Main tip',18,ink,'Segoe UI','start');
dot(192,543,6,ink);label(208,550,'Side tip',18,ink,'Segoe UI','start');
for(const [x,c,s] of [[370,'#26665c','Pulls left'],[545,'#a44a27','Pulls right']]){
  segment(x,543,x+32,543,6,c);label(x+45,550,s,18,ink,'Segoe UI','start');
}
label(1218,550,'Both tips sample the same scent field.',18,ink,'Segoe UI','end');
label(42,593,'From ticks 40 to 53 all four side tips lay behind the body. The second meal arrived at tick 44.',22,ink,'Georgia','start');
fs.writeFileSync(process.argv[2],svg+'</svg>',{flag:'wx'});
