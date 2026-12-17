// Recorded choices only. Never called by the swimmer.
const watchPen=Pyro.kit(el('watchPlot').getContext('2d'));
function showWatch(){
  const p=watchPen,run=watchData[el('watchRun').value],i=Number(el('watchEye').value);
  const rows=run[i], label=(s,x,y,size=26,bold=false)=>p.label(s,x,y,{size,bold});
  p.ground(800,940);
  label('Where did Cajal look?',38,62,43,true);
  label('Observer '+rows.seed+'   /   last 12 seconds of choices',40,110,28);
  label('Arm',38,168,24,true);
  for(let n=0;n<8;n++){
    const y=201+43*n;
    label(String(n+1),52,y+8,26);
    p.seg(100,y,754,y,{a:.23});
  }
  rows.picks.forEach((v,n)=>p.knot(105+10.9*n,201+43*Math.floor(v/32),5.2,.88));
  label('36 s',92,556);label('48 s',697,556);
  p.seg(40,583,760,583,{a:.5});
  const arm=1+Math.floor(rows.top/32),cell=rows.top%32;
  label('Favourite   /   arm '+arm+'   /   cell '+cell,40,640,35,true);
  label('What that cell did in the next 2 seconds',40,683,27);
  p.seg(55,793,740,793,{a:.3});
  p.line(rows.trace.map((v,j)=>[55+6.9*j,793-83*v]),{w:4,a:.93,seed:14});
  label('48 s',40,912);label('50 s',690,912);
  el('watchReply').textContent='Cajal returned to this cell '+rows.picks.filter(x=>x===rows.top).length+
    ' times in 60 choices. He caught '+rows.hits+' changing windows. A random observer caught '+rows.random+'.';
}
el('watchRun').onchange=el('watchEye').onchange=showWatch;
showWatch();
