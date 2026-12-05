const fs=require('fs'); const html=fs.readFileSync(process.argv[2],'utf8'); const js=html.split('<script>')[1].split('// ---------- UI')[0];
eval(js + `
const DAYS=Array.from({length:20},(_,i)=>1000+i);
function runDays(b){const t={p:0,food:0,mates:0,caught:0,touch:0};for(const d of DAYS){const w=newWorld(d);while(w.t<60)step(w,b);t.p+=points(w);t.food+=w.eaten;t.mates+=w.mates;t.caught+=w.caught;t.touch+=w.touchN/w.n;}for(const k in t)t[k]=+(t[k]/DAYS.length).toFixed(2);return t;}
const B=(op,...l)=>({op,lines:l.map(x=>typeof x==='string'?{u:x,s:1}:x)});
const tests={ empty:B('switch'), seek:B('switch','seek'), seek2:B('switch','seek2'), hand:B('switch','flee','avoid','listen','seek'), hand2:B('switch','flee','avoid2','listen','seek2'),
 fleeSeek:B('switch','flee','seek'), learned:B('learned','flee','avoid','listen','seek'), blend:B('blend','flee','avoid','listen','seek'), seekFirst:B('switch','seek','flee','avoid'), seekMirror:B('switch',{u:'seek',s:-1}), seekX2:B('switch',{u:'seek',s:2}), seekHalf:B('switch',{u:'seek',s:0.5}), orbit:B('switch','orbit'), hug:B('switch','hug'), fleeOnly:B('switch','flee') };
for(const [k,b] of Object.entries(tests)) console.log(k.padEnd(11), JSON.stringify(runDays(b)));
`);
