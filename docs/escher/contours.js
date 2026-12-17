// Each destination gives an endpoint and optional signed bow height in local units.
// Reuse four measured pen performances. Register joins exactly at their endpoints.
function penPath(vertices,close=false) {
  const path=[vertices[0].slice(0,2)];
  const edges=vertices.slice(1);
  if(close) edges.push(vertices[0]);
  for(const [x,y,bend=0,kind=bend?'bow':'line'] of edges) {
    const [a,b]=path.at(-1),dx=x-a,dy=y-b,d=Math.hypot(dx,dy);
    if(!d) throw Error('Empty pen edge');
    const mark=penMarks[kind];
    for(const [u,v] of mark.slice(1,-1)) path.push([a+u*dx-bend*v*dy/d,b+u*dy+bend*v*dx/d]);
    path.push([x,y]);
  }
  return path;
}

function composeContours(amount) {
  const forms={};
  let strokes;
  function outline(name,points,radius) {
    strokes=[{points:penPath(points,true),profile:true,width:1,fill:'paper'}];
    forms[name]={strokes,radius};
  }
  function mark(points,width=.55,paint=null) {
    strokes.push({points:penPath(points,!!paint),fill:'air',width,paint});
  }
  function spot(x,y,rx,ry,paint,width=.5) {
    const points=penMarks.loop.map(([u,v])=>[x+rx*(2*u-1),y+ry*2*v]);
    points[points.length-1]=points[0];
    strokes.push({points,width,fill:'air',paint});
  }
  function jewel(x,y,r) {
    spot(x,y,r,r*.94,'ochre',1);
    spot(x,y,r*.76,r*.72,'paper');
    spot(x,y,r*.57,r*.54,'sea');
    spot(x,y,r*.33,r*.29,'ink');
    spot(x-1,y-1,r*.14,r*.13,'paper',.25);
  }

  // Rounded gill cover and overlapping scale rows. Scales are attached
  // to a single segment, so the marks follow each vertebra independently.
  outline('gill',[[-18,-9,-2],[-9,-19,1],[9,-19,1],[17,-12,1.8],
    [20,-3,.9],[18,0],[20,3],[17,12,1],[9,19,1.8],[-9,19,1],[-18,9,1]],18);
  mark([[-9,-17],[-10,17,-6]],1.15);
  mark([[-5,-16],[-6,16,-5]],.58);
  mark([[18,0],[12,0,-.8]],.95);
  for(const side of [-1,1]) {
    spot(11,side*5,1.2,.72,'ink');
    mark([[-12,side*12],[-4,side*5,side*1],[5,side*4,side*.8]],.48);
    for(let i=0;i<4;i++) spot(-5+i*2,side*(9-i*.9),.48,.5,'ochre',.25);
  }
  outline('scute',[[-14,-13,-2],[-8,-20,1],[11,-19,1],[11,19,1],
    [-8,20,1],[-14,13,1],[-16,0,.8]],19);
  for(let i=0;i<2;i++) for(let j=0;j<4;j++) {
    const x=6-i*10,y=-17+j*8+i*2;
    mark([[x,y],[x,y+8,-(2+amount*2)]],.65);
    spot(x-1,y+4,.72,.72,j===1?'rust':'ochre',.22);
  }
  mark([[-14,0],[10,0,.85,'wave']],.85);
  outline('fork',[[9,-3,-.4],[-11,-15,-2],[-31,-21,2.1],[-20+amount*14,0,-1.7],
    [-31,21,-1.7],[-11,15,2.1],[9,3,-2]],15);
  strokes[0].points.reverse();
  for(const s of [-1,1]) for(let i=0;i<5;i++)
    mark([[7,s*1.6],[-9-i*4,s*(3+3.85*i),s*1.6]],i===4?1:.5);
  for(const s of [-1,1]) spot(-18,s*14,2,1.4,'ochre');

  // Use world-sized detail in the grip before the original rod's narrow scale.
  const bevel=1.5+amount*4;
  outline('sleeve',[[-10,-19+bevel],[-10+bevel,-19],[10-bevel,-19],[10,-19+bevel],
    [10,19-bevel],[10-bevel,19],[-10+bevel,19],[-10,19-bevel]],19);
  for(const s of [-1,1]) {
    mark([[s*6,-16],[s*6,16,s*.8]],.85);
    for(let j=0;j<4;j++) mark([[-4,s*(8+j*2)],[4,s*(8+j*2)]],.54);
  }
  spot(0,0,4.7,3.8,'ochre');spot(0,0,2.8,2.2,'ink');
  outline('grip',[[-17,-14],[-16.7,-18],[-10,-18],[-10,-11],[10,-11],[10,-18],
    [16.7,-18],[17,-14],[17,14],[16.7,18],[10,18],[10,11],[-10,11],[-10,18],[-16.7,18],[-17,14]],12);
  for(let i=-5;i<=5;i++) for(const s of [-1,1])
    mark([[i-.55,-9*s],[i+.55,9*s]],.16);
  for(const s of [-1,1]) for(let i=0;i<4;i++) mark([[s*(14+i*.6),-16],[s*(14+i*.6),16]],.2);

  // The left and right wings share the same curved edges. Wind reflected
  // outlines in the original direction to preserve outward normals.
  for(const side of [-1,1]) {
    const scallop=1.2+amount*3;
    outline(side<0?'fore_l':'fore_r',[[0,0],[18,-29,2],[49,-48,3],[81,-50,4],
      [78,-32,2],[70,-17,scallop],[57,-4,scallop],[41,5,scallop],[20,9,2],[1,6,2]],19);
    mark([[2,1],[29,-26,1],[62,-43,3],[78,-47],[58,-35,-1],[29,-18,-1]],.9,'ochre');
    for(const [x,y] of [[74,-33],[68,-18],[55,-6],[39,3],[20,7]])
      mark([[1,4],[30,-9,2],[x,y,3]],.85);
    mark([[17,-25],[43,-24,-4],[58,-6,3]],.7);
    mark([[60,-43],[68,-22,2],[57,-9,2]],1.3);
    jewel(48,-23,10+amount*3);
    for(const [x,y,r] of [[71,-38,3],[67,-29,1.8],[60,-15,2.2],[49,-5,2.6],[37,0,1.8],[21,-16,1.6]])
      spot(x,y,r,r*.83,'paper');
    outline(side<0?'hind_l':'hind_r',[[0,0],[40,-18,3],[66,-10,5],[64,9,3],
      [55,24,scallop],[42,34,scallop],[35,52+amount*8,-1],[28,32,1],
      [15,30,scallop],[5,16,2]],18);
    for(const [x,y] of [[62,6],[51,21],[40,31],[29,29],[16,27]])
      mark([[3,2],[x,y,-3]],.78);
    mark([[8,16],[28,24,-3],[47,20,-2],[59,9,-2]],1.6);
    jewel(37,8,9);
    for(let j=0;j<5;j++) spot(19+j*8,26-Math.pow(j-1.6,2)*1.5,1.8,1.6,'rust');
    if(side<0) for(const key of ['fore_l','hind_l'])
      for(const pen of forms[key].strokes)
        pen.points=pen.points.map(([x,y])=>[-x,y]).reverse();
  }
  outline('thorax',[[0,-23,2],[8,-13,2],[7,10,2],[5,26,1],[0,38,1],
    [-5,26,1],[-7,10,1],[-8,-13,2]],14);
  for(let j=0;j<6;j++) {
    const w=6.5-j*.55;
    mark([[-w,j*5],[w,j*5,-2]],1);
  }
  for(const s of [-1,1]) {
    mark([[s*2,-18],[s*15,-40,-s*4],[s*24,-45,s*2]],.94);
    spot(s*24,-45,1.6,2,'ink');
    spot(s*5,-14,2.5,3.5,'ink');
    spot(s*5,-15,.9,1.1,'paper',.2);
  }
  return forms;
}

function makeMoth() {
  const parts=[{id:'body',role:'body',form:'thorax',rest:[0,0,0],layer:8,scale:[1,1],material:'solid',sockets:{}}];
  const joints=[];
  for(const side of [-1,1]) for(const front of [true,false]) {
    const id=(front?'fore':'hind')+(side<0?'_l':'_r'), y=front?-8:3;
    parts[0].sockets[id]=[side*3,y];
    parts.push({id,role:'wing',form:id,rest:[side*3,y,0],layer:(front?4:1)+side,
      scale:[1,1],material:front?'thin':'solid',sockets:{base:[0,0]}});
    joints.push({id,between:['body',id],ports:[id,'base'],kind:'hinge',
      wave:[side*(front ? .15 : .1),2.6,front?0:-.7]});
  }
  return {format:'drawing-rig-v2',root:'body',parts,joints,drive:[0,0,0]};
}
