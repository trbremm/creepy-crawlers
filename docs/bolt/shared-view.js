import {visit,difference} from './shared-light.js';
import {school} from './shared-weights.js';
import {mean,predict,pascal} from './shared-read.js';

const $=id=>document.getElementById(id);
const pen=Pyro.kit($('board').getContext('2d'));
const brown='#a84215',blue='#185875',green='#23654e';
const lux=x=>(x>0?'+':'')+x.toFixed(1)+' lx';
let seed=94001,show=false;
const initial=school.arms[school.pick];
$('group').value=initial.name;
$('exponent').value=String(initial.alpha);

function plot(x,y,w,h,room,title,observed,forecast){
  pen.plate(x,y,w,h);
  pen.label(title,x+18,y+32,{size:26,bold:true});
  const line=(values,col)=>{
    const points=values.map((v,i)=>[x+18+(w-36)*i/7,y+h-14-(h-61)*v/1500]);
    pen.line(points,{col,w:4,ends:false,wob:0});
    for(const [a,b] of points)pen.ball(a,b,4,{fill:col,w:1});
  };
  line(room.first,brown);
  if(forecast)line(forecast,blue);
  if(observed)line(room.now,green);
  const delta=forecast?mean(forecast)-mean(room.first):mean(difference(room));
  pen.label(lux(delta),x+w-16,y+32,{align:'right',size:24,col:forecast?blue:green});
}

function render(){
  const scene=$('lighting').value,level=Number($('level').value)/100;
  const {rooms}=visit(seed,0,scene,level);
  const visible=rooms.slice(0,8),target=rooms[8];
  const arm=school.arms.find(a=>a.name===$('group').value&&String(a.alpha)===$('exponent').value);
  const masses=arm.alpha==='pascal'?pascal(4):[1,2,4,8].map(n=>n**(1-arm.alpha));
  $('bands').textContent=masses.map(x=>+(25*x/mean(masses)).toFixed(1)+'%').join(' · ');
  const {forecast,shift}=predict(visible,target.first,arm);
  pen.ground(900,795,3);
  visible.forEach((room,i)=>plot(16+440*(i%2),14+144*Math.floor(i/2),426,132,room,'Room '+(i+1),true));
  plot(16,592,866,186,target,show?'9 · Forecast and observation':'9 · Forecast',show,forecast);
  $('sky').textContent=Math.round(100*level)+'%';
  $('sunLabel').hidden=scene==='local'||scene==='independent';
  $('sunLabel').style.display=$('sunLabel').hidden?'none':'block';
  $('observed').textContent=lux(mean(visible.flatMap(difference)));
  $('expected').textContent=lux(mean(shift));
  $('actual').textContent=show?lux(mean(difference(target))):'Hidden';
  $('error').textContent=show?mean(forecast.map((v,i)=>Math.abs(v-target.now[i]))).toFixed(1)+' lx':'—';
  $('reveal').textContent=show?'Hide room 9':'Reveal room 9';
  $('sample').textContent='Apartment '+seed+' · model '+arm.models[0].seed;
}
$('nextRoom').onclick=()=>{seed++;show=false;render();};
$('reveal').onclick=()=>{show=!show;render();};
for(const id of ['level','lighting','group','exponent'])$(id).oninput=render;
render();
