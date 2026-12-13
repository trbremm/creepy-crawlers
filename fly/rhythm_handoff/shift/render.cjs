'use strict';
// Plot the first frozen checkpoint on a controlled example.
const fs=require('node:fs');
const m=require('./s1.json');
const rows=require('./contrast.json').filter(r=>r.n===1);
const ink='#152f42',blue='#116d8a',red='#b74630';
let svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="590" viewBox="0 0 1000 590"><title>One shift, two retinal rings</title><rect width="100%" height="100%" fill="#faf8ef"/><g font-family="Segoe UI, sans-serif" fill="'+ink+'">';
const label=(x,y,s,size=16,weight=400)=>svg+='<text x="'+x+'" y="'+y+'" font-size="'+size+'" font-weight="'+weight+'">'+s+'</text>';
const line=(x,y,u,v,c,w=1)=>svg+='<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+c+'" stroke-width="'+w+'"/>';
label(42,53,'One shift, two retinal rings',32,700);
label(42,87,'Frozen reader 1   /   12 columns   /   1 ms apart   /   one bright spot moving right by 0.04 column',18);
function pos(i,x,r=94){return [x+r*Math.sin(i*Math.PI/6),242-r*Math.cos(i*Math.PI/6)];}
for(const [x,t] of [[169,0],[460,.04]]){
  const ring=Array.from({length:12},(_,i)=>.6*Math.exp(-.5*((((i-1.6-t+18)%12)-6)/.55)**2));
  for(let i=0;i<12;i++){
    line(...pos(i,x),...pos(i+1,x),'#c4cbd0',2);
    const [u,v]=pos(i,x);
    svg+='<circle cx="'+u+'" cy="'+v+'" r="'+(4+15*ring[i])+'" fill="'+ink+'"/>';
    for(let j=0;j<8;j++){
      const a=ring[(i+11)%12],b=ring[i],c=ring[(i+1)%12];
      const h=Math.tanh(m.bias[j]+a*m.w[0][j]+b*m.w[1][j]+c*m.w[2][j]);
      const [px,py]=pos(i+(j-3.5)*.084,x,119);
      svg+='<circle cx="'+px+'" cy="'+py+'" r="2.7" fill="'+(h<0?red:blue)+'" opacity="'+(.15+.85*Math.abs(h))+'"/>';
    }
  }
  label(x-56,395,t?'Current ring':'Delayed ring',18,600);
}
label(643,169,'What the rings encode',20,700);
label(643,209,'Dark dots show retinal brightness.');
label(643,238,'Outer dots show eight learned filters');
label(643,261,'in one orientation per column.');
label(643,297,'Blue is positive. Rust is negative.');
label(643,328,'The readout compares each response');
label(643,351,'with its mirror on the other ring.');
line(42,418,955,418,'#bac5c9');
label(42,452,'Same speed, different estimates',20,700);
label(42,479,'Mean over 120 starting positions');
label(42,506,'in columns per tick.');
label(42,548,'The vertical mark is the true shift.');
for(let i=0;i<3;i++){
  const y=462+36*i;
  label(416,y+5,['Faint','Medium','Bright'][i]);
  line(520,y,520+rows[i].mean*8000,y,blue,14);
  label(876,y+5,rows[i].mean.toFixed(4),16,600);
}
line(840,444,840,552,red,3);
fs.writeFileSync('../../../docs/volume/retinal-shift.svg',svg+'</g></svg>\n');
{
const parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 510" width="1050" height="510"><title>Middle fields and Pascal path counts</title><rect width="1050" height="510" fill="#11273b"/><g font-family="Segoe UI, sans-serif" fill="#f6f2e7">'];
const label=(x,y,t,s=17,c='#f6f2e7')=>parts.push('<text x="'+x+'" y="'+y+'" font-size="'+s+'" fill="'+c+'">'+t+'</text>');
const line=(x,y,a,b)=>parts.push('<path d="M'+x+' '+y+'L'+a+' '+b+'" stroke="#6d8a9d" stroke-width="2"/>');
const dot=(x,y,r,c)=>parts.push('<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>');
const colors=['#62d6c5','#ffcc76','#fc9177'];
label(40,50,'Between two retinal rings',32);
label(40,84,'36 comparison sites per layout   /   12 input columns   /   one tick apart',18);
for(let i=0;i<36;i++){
  const a=(i-1)*Math.PI/18,z=(i%3-1)*2/3,r=Math.sqrt(1-z*z);
  dot(165+97*Math.sin(a),232-97*Math.cos(a),5,colors[0]);
  dot(475+106*r*Math.sin(a),232+94*z-42*r*Math.cos(a),5,colors[i%3]);
}
label(126,240,'Ring',25);label(422,375,'Sphere',24);label(115,375,'Ring',24);
for(let row=0;row<2;row++)for(let i=0;i<=row;i++)for(let d of [-1,1]){
  const x=820+(i-row/2)*132,y=144+row*88;
  line(x,y,x+66*d,y+88);
}
for(let row=0;row<3;row++)for(let i=0;i<=row;i++){
  const x=820+(i-row/2)*132,y=144+row*88;
  for(let k=0;k<12;k++)dot(x+44*Math.cos(k*Math.PI/6),y+21*Math.sin(k*Math.PI/6),3.8,colors[row===2?i:0]);
  label(x-6,y+6,row===2&&i===1?'2':'1',18);
}
label(752,375,'Pascal paths',24);
label(40,427,'Each split moves half a column. The center receives two paths. The outer rings receive one each.',19);
label(40,466,'Only the three final rings are evaluated. Earlier branches show the equivalent routing.',17,'#bbd3e4');
parts.push('</g></svg>');
fs.writeFileSync('../../../docs/volume/retinal-middle.svg',parts.join('')+'\n');
}
