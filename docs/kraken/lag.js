const lagPen=Pyro.kit(el('lagPlot').getContext('2d'));
function showLag(){
  const p=lagPen,n=Number(el('lagShift').value),v=lagData.tape;
  const label=(s,x,y,size=26,bold=false)=>p.label(s,x,y,{size,bold});
  p.ground(800,710);
  label('Can Cajal feel a timing change?',35,58,37,true);
  label('Cell 11   /   two arms   /   480 ms of swimming',35,109,27);
  for(const [j,y] of [245,443].entries()){
    label(j?'Arm 5   /   shifted by '+20*n+' ms':'Arm 8   /   held still in time',40,y-88,28,true);
    p.seg(48,y,748,y,{a:.25});
    const line=shift=>v.map((_,k)=>[50+30*k,y-v[(k+shift)%24][j]*65]);
    if(j&&n)p.line(line(0),{a:.25,w:3,seed:3});
    p.line(line(j*n),{a:.93,w:5,seed:3});
  }
  const score=lagData.scores[n];
  label('Chance of a shifted report',39,583,31,true);
  label(Math.round(100*score)+'%',648,583,37,true);
  p.seg(50,630,744,630,{a:.14,w:16});
  p.seg(50,630,50+694*score,630,{a:.88,w:16});
  label('Original',40,687);label('Shifted',642,687);
  el('lagReply').textContent=(n*20)+' ms shift. Mean response across three trained readers and 24 samples.';
}
el('lagShift').oninput=showLag;
showLag();
