// Explicit sketch vocabulary and geometry. No learned parser on this route.
const descriptions=[
  'Draw a long, tapering tentacle curling to the right, with twelve round suckers along the left side and dark spots down the middle.',
  'Sketch a green stem bending left with seven pointed leaves on both sides. Put a gold flower with nine petals at the tip.',
  'Draw a wavy blue ribbon with six gold stars down the center and small spikes along both edges.',
  'A red circle on the left. A tall blue oval in the middle. A gold triangle on the right.'
];
const paints={red:'#bc5541',blue:'#447c90',green:'#709253',gold:'#d49b3d',
  yellow:'#efc452',orange:'#dc7932',purple:'#885e89',brown:'#936044',
  black:'#39271e',white:'#fff2d6',teal:'#36877d',pink:'#dc8c89',dark:'#613a29'};
const forms=/\b(tentacle|appendage|arm|tube|vine|stem|ribbon|branch|feather|leaf|circle|oval|ellipse|triangle|square|rectangle|star|flower)\b/;
const ornament=/\b(suckers?|cups?|discs?|leaves|spikes?|thorns?|dots?|spots?|rings?|stripes?|bands?|veins?|stars?|petals?|barbs?)\b/;
const colorWord=new RegExp('\\b('+Object.keys(paints).join('|')+')\\b');
function describe(text) {
  const numbers='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split(' ');
  let s=text.toLowerCase().replace(/[-–]/g,' ').replace(/\bsuction cups?\b/g,'suckers')
    .replace(/\bs shaped\b/g,'wavy').replace(/\bcentre\b/g,'center')
    .replace(/\b[a-z]+\b/g,w=>numbers.includes(w)?numbers.indexOf(w):w);
  if(!forms.test(s))return null;
  s=s.replace(/\b1 (side|edge)\b/g,'left')
    .replace(/\b2 rows of\b/g,'both')
    .replace(/\b(?:that |which )?(?:gets|grows|becomes) (?:thinner|narrower) (?:towards? |at )?(?:the )?tip\b/g,'tapering')
    .replace(/\b(?:thick|wide) (?:at the )?base (?:and |to )?(?:a )?(?:thin|narrow|pointed) tip\b/g,'thick tapering')
    .replace(/\b(?:on|along) (?:the |its )?underside\b/g,'right')
    .replace(/\b(?:on|along) (?:the |its )?inside\b/g,'inner')
    .replace(/\b(?:on|along) (?:the |its )?outside\b/g,'outer')
    .replace(/\b(?:next to|beside) (?:a |an )/g,'. ')
    .replace(/\band (?:a |an )(?=[^.]*?\b(?:circle|square|triangle|oval|rectangle|flower|stem|ribbon|tentacle)\b)/g,'. ');
  const pair=s.match(/^([^.;]+?) (above|below|to the left of|to the right of) (?:a |an |the )([^.;]+)[.]?$/);
  if(pair&&forms.test(pair[1])&&forms.test(pair[3])){
    const [first,second]=({above:['top','bottom'],below:['bottom','top'],
      'to the left of':['left','right'],'to the right of':['right','left']})[pair[2]];
    s=pair[1]+' '+first+'. '+pair[3]+' '+second;
  }
  let mode='paper',sun=225;
  s=s.replace(/\b(?:under|behind|in) (?:a )?(glass|water|polished silver|silver)\b/g,(_,m)=>{
    mode=m.endsWith('silver')?'silver':m;return '';
  }).replace(/\b(?:light|lit) from (?:the )?((?:upper |lower |top |bottom )?(?:left|right)|above|below)\b/g,(_,d)=>{
    sun=d==='above'?270:d==='below'?90:(d.endsWith('left')?180:0)+
      (/upper|top/.test(d)?1:/lower|bottom/.test(d)?-1:0)*(d.endsWith('left')?45:-45);
    sun=(sun+360)%360;return '';
  });
  const scene=[];
  for(const clause of s.split(/[.;\n]+|,?\s+and\s+(?=(?:put|draw|add|place|sketch)\b)/).filter(c=>c.trim())) {
    let rest=clause;
    function take(re, fallback='') {
      const match=rest.match(re);
      if(!match)return fallback;
      rest=rest.replace(re,' ');
      return match[1]||match[0];
    }
    const kind=take(forms);
    if(!kind && !scene.length)throw Error('Start with a shape such as a stem, ribbon or oval.');
    const anchor=take(/\b(?:at|on) (?:its |the )?(tip|base|end)\b/);
    if(anchor&&!scene.length)throw Error('Draw the supporting shape first.');
    const title=kind?clause.split(forms)[0]:'';
    const obj=kind?{kind,anchor,marks:[],paint:title.match(colorWord)?.[0]||'',
      size:title.match(/\b(tiny|small|large|big)\b/)?.[0]||''}:scene.at(-1);
    if(kind) {
      if(obj.paint)take(colorWord);
      if(obj.size)take(/\b(tiny|small|large|big)\b/);
      scene.push(obj);
    }
    const bend=take(/\b(straight|curv(?:e|ed|ing|es)|bend(?:ing|s)?|curl(?:y|s|ed|ing)?|wavy|undulating|arched)\b(?:\s+(?:(?:to|towards?) )?(?:the )?(?:left|right)\b)?/);
    if(bend) {
      obj.bend=bend;
      obj.flip=/\b(?:curv\w*|bend\w*|curl\w*|arched)\s+(?:(?:to|towards?) )?(?:the )?left\b/.test(clause);
    }
    for(const [key,re] of Object.entries({
      width:/\b(thick|fat|broad|wide|thin|slender|narrow|skinny)\b/,
      length:/\b(short|long|tall)\b/,
      tip:/\b(taper(?:ing|ed|s)?|pointed tip|blunt|uniform)\b/,
      horizontal:/\b(horizontal|sideways)\b/
    })){
      const value=take(re);
      if(value)obj[key]=value;
    }
    const pattern=take(/\b(striped|spotted)\b/);
    if(pattern)rest+=pattern==='striped'?' and stripes':' and spots';
    for(const group of rest.split(/,|\band\b|\bwith\b|\bplus\b/)){
      rest=group;
      const name=take(ornament);
      if(name) {
        const count=Number(take(/\b(\d+)\b/,name==='petals'?8:10));
        if(count<1||count>48)throw Error('Use 1 to 48 marks per group.');
        const side=take(/\b(both|each|left|right|middle|center|inner|outer)\b/,
          /leaves|spike|thorn|vein|barb/.test(name)?'both':/sucker|cup/.test(name)?'left':'center');
        const size=take(/\b(tiny|small|large|big)\b/);
        const paint=take(colorWord);
        obj.marks.push({name,count,size,paint,side:
          side==='inner'?(obj.flip?'left':'right'):side==='outer'?(obj.flip?'right':'left'):side});
      }else{
        const pos=take(/\b(left|right|center|middle|top|bottom)\b/);
        if(pos)obj.position=pos;
      }
      const extra=rest.replace(/\b(please|draw|sketch|illustrate|show|paint|make|me|put|place|add|give|it|has|have|a|an|the|of|its|on|to|towards|at|along|down|up|from|in|around|sides?|edges?|row|rows|repeated|vertical|line|round|circular|pointed|evenly|spaced|running|runs|growing|grows|that|which|is|into|tip|base|octopus|vertical|upright)\b/g,' ').replace(/[?!\s]+/g,' ').trim();
      if(extra)throw Error('I could not place "'+extra+'". Try a shape, a count and a side.');
    }
  }
  if(scene.length>12)throw Error('Use up to twelve shapes.');
  for(const o of scene) {
    if(o.kind==='tentacle'&&!o.marks.length)o.marks.push({name:'suckers',count:12,side:'left'});
    if(o.kind==='feather'&&!o.marks.length)o.marks.push({name:'barbs',count:36,side:'both'});
    if(o.kind==='flower'&&!o.marks.length)o.marks.push({name:'petals',count:8,side:'both'});
  }
  return {scene,mode,sun};
}

function drawDescription(plan,ctx,time,sun,layer=null) {
  const tau=Math.PI*2,ink='#4d2c1b',cream='#ffedc5';
  const unit=a=>[Math.cos(a),Math.sin(a)];
  const add=([x,y],[u,v],r)=>[x+r*u,y+r*v];
  const lamp=unit(sun*tau/360);
  const sizes={tiny:.36,small:.6,big:1.13,large:1.13};
  const bounds=[],pins=[];
  let seed=217;
  const rand=()=>((seed=seed*16807%2147483647)/2147483647);
  function stroke(points,fill,line=ink,w=2) {
    ctx.beginPath();points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
    if(fill){ctx.closePath();ctx.fillStyle=fill;ctx.fill();}
    if(line){ctx.strokeStyle=line;ctx.lineWidth=w;ctx.stroke();}
  }
  function ellipse(p,a,b,angle,fill,line=ink,w=2){
    ctx.beginPath();ctx.ellipse(...p,a,b,angle,0,tau);
    ctx.fillStyle=fill;ctx.fill();
    if(line){ctx.lineWidth=w;ctx.strokeStyle=line;ctx.stroke();}
  }
  function emblem(kind,p,r,angle,paint){
    if(/star|triangle|square|rectangle/.test(kind)){
      const n=kind.startsWith('star')?10:kind==='triangle'?3:4;
      const shape=Array.from({length:n},(_,i)=>{
        const v=unit(angle+tau*i/n+(n===4?tau/8:0));
        if(kind==='rectangle')v[1]*=.62;
        return add(p,v,n===10&&i%2?r*.46:r);
      });
      stroke(shape,paint);stroke(shape.map(q=>add(p,[q[0]-p[0],q[1]-p[1]],.83)),null,cream,1.3);
    }else ellipse(p,r,/oval|ellipse/.test(kind)?r*.63:r,angle,paint);
  }
  ctx.save();ctx.lineJoin='round';ctx.lineCap='round';
  if(!layer) Pyro.kit(ctx).ground(1200,780);
  const roots=plan.scene.filter(o=>!o.anchor);
  let index=0,previous;
  for(const o of plan.scene) {
    const n=roots.length,slot=1080/n;
    let x=60+slot*(index+.5),y=390;
    if(o.position==='left')x=235;
    if(o.position==='right')x=965;
    if(['middle','center'].includes(o.position))x=600;
    if(o.position==='top'){x=600;y=188;}
    if(o.position==='bottom'){x=600;y=592;}
    if(o.anchor)[x,y]=previous[o.anchor==='base'?0:1];
    else index++;
    const scale=(sizes[o.size]||1)*(o.anchor? 0.45:1);
    const radius=Math.min(232,slot*.37,o.position?143:270)*scale*(o.length==='tall'?1.16:1);
    const paint=paints[o.paint]||(/stem|leaf|vine/.test(o.kind)?'#839359':'#d18a57');
    const axis=/tentacle|arm|appendage|stem|tube|ribbon|vine|branch|leaf|feather/.test(o.kind);
    const radial=o.kind==='flower';
    let sample;
    if(axis){
      const curl=/curl/.test(o.bend),wave=/wavy|undulating/.test(o.bend);
      const factor=o.bend==='straight'?0:curl?1:wave? 0.72:o.bend? 0.65:/tentacle|arm|vine|appendage/.test(o.kind)? 0.75:0;
      const path=[[0,0]],angles=[];
      for(let i=0;i<=200;i++){
        const t=i/200;
        const turn=curl?(-.86+3.95*t**2.5):wave?Math.sin(tau*t*1.35):(-1+2*t);
        const a=(o.horizontal?0:-tau/4)+(o.flip?-1:1)*factor*(turn+.065*t*Math.sin(time*1.3));
        angles.push(a);
        if(i<200)path.push(add(path[i],unit(a),1));
      }
      const range=k=>{const v=path.map(p=>p[k]);return [Math.min(...v),Math.max(...v)];};
      const [l,h]=range(0),[u,d]=range(1);
      const slender=/thin|narrow|slender|skinny/.test(o.width);
      const width=(slender? 0.52:o.width?1.38:1)*(/stem|branch|vine|feather/.test(o.kind)?5:o.kind==='leaf'?43:23);
      const taper=o.tip?!/uniform|blunt/.test(o.tip):/tentacle|arm|appendage|branch|feather/.test(o.kind);
      const pad=Math.max(width*1.4,o.marks.some(m=>/leaves|barb/.test(m.name))?55:0);
      const k=Math.min((slot-20)/(h-l+2*pad),(o.length==='long'?680:612)/(d-u+pad*2),o.length==='long'?5:4.15)
        *Math.min(1.06,scale)*(o.length==='short'? 0.62:1);
      sample=t=>{
        const i=Math.round(200*t),a=angles[i],p=path[i];
        const r=k*width*(o.kind==='leaf'? 0.025+Math.sin(Math.PI*t)**.86:taper?1-.96*t:1);
        return {p:[x+k*(p[0]-(l+h)/2),y+k*(p[1]-(u+d)/2)],a,r,v:unit(a+tau/4)};
      };
      const spine=path.map((_,i)=>sample(i/200));
      // Round the cut end with a shallow elliptical cap.
      const base=spine[0];
      const cap=Array.from({length:31},(_,i)=>{
        const theta=Math.PI*i/30;
        return add(add(base.p,base.v,base.r*Math.cos(theta)),unit(base.a),-.32*base.r*Math.sin(theta));
      });
      const edge=side=>spine.map(({p,v,r})=>add(p,v,r*side));
      const silhouette=edge(-1).concat(edge(1).reverse(),cap);
      stroke(silhouette,paint,ink,3);
      ctx.save();ctx.clip();
      for(const {p,v,r,a} of spine){
        const light=v[0]*lamp[0]+v[1]*lamp[1];
        for(let j=0;j<20;j++){
          const f=rand()*2-1;
          const shade=f*light;
          const q=add(p,v,f*r);
          if(rand()<.15+f*f*.54)
            ellipse(q,.4+rand()*1.25,.55+rand(),a,shade<.12?'#53291285':'#ffe6ae99',null);
        }
        if(rand()<.66){
          const side=light>0?-1:1;
          stroke([add(p,v,r*side),add(add(p,v,r*side*(.4+rand()*.5)),unit(a),5)],null,'#55261766',1.25);
        }
      }
      for(const f of [-.88,-.8,.82,.9])stroke(spine.map(({p,v,r})=>add(p,v,r*f)),null,f<0?'#ffe9b680':'#54221061',1.5);
      ctx.restore();
      stroke(cap,null,ink,2.4);
      bounds.push(silhouette);
    }else{
      const angle=o.horizontal?0:-tau/4;
      if(!radial)emblem(o.kind,[x,y],radius,angle,paint);
      sample=t=>({p:[x,y+radius*(1-2*t)],r:radius,a:angle,v:[1,0]});
    }
    previous=[sample(0).p,sample(1).p];
    if(layer) layer.push({origin:[x,y],base:previous[0],tip:previous[1]});
    for(const m of o.marks){
      const sides=['both','each'].includes(m.side)?[-1,1]:[m.side==='right'?1:['middle','center'].includes(m.side)?0:-1];
      const petals=/petal/.test(m.name);
      for(let i=0;i<m.count;i++)for(const side of petals?[1]:sides){
        const t=.07+.85*(i+.5)/m.count;
        let {p,v,r,a}=sample(t);
        const f=sizes[m.size]||1;
        const color=paints[m.paint];
        if(petals){
          const angle=tau*i/m.count;
          ellipse(add([x,y],unit(angle),radius*.55),radius*.51,radius*Math.min(.31,2.1/m.count),angle,paint);
          stroke([add([x,y],unit(angle),radius*.2),add([x,y],unit(angle),radius*.85)],null,cream,1.6);
          continue;
        }
        const q=add(p,v,side*r*.66);
        const b=Math.max(2,Math.min(r*.42,axis?Math.hypot(...sample(.5).p.map((z,j)=>z-sample(.495).p[j]))*75/m.count:radius*.72/m.count))*f;
        pins.push([m.name,...q]);
        if(/sucker|cup|ring|disc/.test(m.name)){
          ellipse(q,b*1.1,b*.91,a,color||cream);
          ellipse(q,b*.8,b*.59,a,'#bc8053',ink,1);
          ellipse(add(q,lamp,-b*.1),b*.57,b*.36,a,ink,null);
          ellipse(add(q,lamp,b*.48),b*.22,b*.11,a,cream,null);
        }else if(/leaves|thorn|spike|barb|vein/.test(m.name)){
          const len=(/leaves|barb/.test(m.name)?Math.min(142,slot*.24)*(1-.36*t):/vein/.test(m.name)?r:Math.min(70,r*2))*f;
          const angle=a+(side||1)*1.03;
          const start=/vein/.test(m.name)?p:add(p,v,side*r*.93);
          const end=add(start,unit(angle),len);
          const mid=add(start,unit(angle),len*.45);
          const leaf=m.name==='leaves',w=len*(leaf? 0.22:/vein|barb/.test(m.name)? 0.035:.18);
          const perp=unit(angle+tau/4);
          const shape=[start,add(mid,perp,w),end,add(mid,perp,-w)];
          if(leaf){
            ctx.beginPath();ctx.moveTo(...start);
            for(const sign of [-1,1])ctx.quadraticCurveTo(...add(mid,perp,w*sign*2),...(sign===1?start:end));
            ctx.fillStyle=color||paint;ctx.fill();ctx.strokeStyle=ink;ctx.lineWidth=2;ctx.stroke();
            stroke([start,end],null,cream,1.5);
          }else stroke(shape,color||cream,ink,1.35);
        }else if(/band|stripe/.test(m.name)){
          stroke([add(p,v,-r),add(p,v,r)],null,color||ink,b*.74);
        }else if(/star/.test(m.name))emblem('star',q,b,a,color||cream);
        else ellipse(q,b*.68,b*.57,a,color||ink,null);
      }
    }
    if(radial)ellipse([x,y],radius*.26,radius*.26,0,ink);
  }
  ctx.restore();
  return {dark:sun*tau/360+Math.PI,pins,bounds};
}
