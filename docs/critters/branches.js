// The drawing reads the watched animal. It supplies no signal.
window.drawBranches = function(canvas, label, q) {
  const c=canvas.getContext('2d'), {lanes,births}=q.extension.state;
  const rows=Object.entries(lanes).filter(([name,l])=>l.on.reduce((a,b)=>a+b)>3 || name===q.last);
  rows.sort((a,b)=>Number(b[0]===q.last)-Number(a[0]===q.last) ||
    b[1].on.filter(Boolean).length-a[1].on.filter(Boolean).length);
  c.fillStyle='#efe3c9'; c.fillRect(0,0,640,244);
  c.font='21px Georgia'; c.fillStyle='#674427';
  c.fillText('Sense',150,30); c.fillText('Controller',303,30); c.fillText('Action',521,30);
  rows.slice(0,3).forEach(([name,l],r)=>{
    const y=65+r*62, xs=[180,238,296,354,412,470,528,380,412];
    const ys=[y,y-5,y+2,y,y-4,y+2,y,y+21,y+21];
    c.fillStyle='#412a19'; c.font=(name===q.last?'bold ':'')+'23px Georgia';
    c.fillText(name,18,y+7);
    for(const [a,b] of [[0,1],[1,2],[2,3],[3,4],[4,5],[5,6],[3,7],[7,8]]){
      const on=l.on[a]&&l.on[b];
      c.strokeStyle=on?'#78451f':'#baa385'; c.lineWidth=on?3:1.5;
      c.setLineDash(on?[]:[4,6]); c.beginPath(); c.moveTo(xs[a],ys[a]);
      c.lineTo(xs[b],ys[b]); c.stroke();
    }
    c.setLineDash([]);
    l.on.forEach((on,j)=>{
      c.fillStyle=on?(j===3?'#713419':'#a36226'):'#cebda3';
      c.beginPath(); c.arc(xs[j],ys[j],on?6+Math.min(6,14*Math.abs(l.v[j])):3,0,Math.PI*2); c.fill();
    });
  });
  const joined=rows.filter(([,l])=>l.on.slice(0,7).every(Boolean)).length;
  label.textContent=births.length+' / '+q.extension.g.budget+' new cells \u00b7 '+joined+
    (joined===1?' complete path':' complete paths')+' \u00b7 '+(births.length?'latest growth on '+births.at(-1)[1]:'waiting for activity');
};
