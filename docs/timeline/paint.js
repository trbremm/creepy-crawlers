// The wall and pigments stay fixed while the moth and light move.
const CaveArt = (() => {
  const tau=Math.PI*2, {sin,cos}=Math, rand=Pyro.hn
  const red='#8c3216', black='#32190d', chalk='#edcb90'
  const series=(n,fn)=>Array.from({length:n},(_,i)=>fn(i))
  const ring=(x,y,a,b)=>series(60,i=>[x+a*cos(i*tau/60),y+b*sin(i*tau/60)])

  // Layer coarse and fine grains, then cut irregular cracks through the rock.
  function stone(g,w,h){
    g.fillStyle='#dca766'
    g.fillRect(0,0,w,h)
    const tile=document.createElement('canvas'), t=tile.getContext('2d')
    for(const scale of [220,100,42,19,7,3,1]){
      tile.width=Math.ceil(w/scale)+1
      tile.height=Math.ceil(h/scale)+1
      const pixels=t.createImageData(tile.width,tile.height)
      let seed=scale+101
      for(let i=0;i<pixels.data.length;i+=4){
        seed=Math.imul(seed,1664525)+1013904223|0
        pixels.data.fill(seed>>>24,i,i+3)
        pixels.data[i+3]=255
      }
      t.putImageData(pixels,0,0)
      g.globalCompositeOperation='overlay'
      g.globalAlpha=scale===1?.26:.19
      g.drawImage(tile,0,0,w,h)
    }
    g.globalAlpha=1
    g.globalCompositeOperation='source-over'
  }

  function paint(canvas,day){
    const g=canvas.getContext('2d'), pen=Pyro.kit(g)
    const w=canvas.width,h=canvas.height, unit=Math.min(h/440,w/570)
    stone(g,w,h)
    g.save()
    g.translate(w/2,h/2)
    g.scale(unit,unit)
    function stroke(points,width=2,col=black){
      pen.nervous(points,{col,w:width,jit:2.8,ends:false})
    }
    function shape(points,color,weight=2){
      g.beginPath()
      for(const [x,y] of points)g.lineTo(x,y)
      g.closePath()
      g.fillStyle=color
      g.fill()
      stroke([...points,points[0]],weight)
    }
    function shell(x,y,a,b,c='#ce8e4a'){
      const poly=ring(x,y,a,b)
      shape(poly,c,2.7)
      pen.hatchPoly(poly,{gap:3,cross:.42,a:.52,broken:.5})
      pen.stipple(x,y+b*.22,a*.88,{ry:b*.72,n:120})
      stroke(series(16,i=>[x+a*.81*cos(3.35+i*.08),y+b*.8*sin(3.35+i*.08)]),2,chalk)
    }
    function leg(pts){
      pen.tube(pts,[5,4,2.4,.4],{fill:'#ba7b43',w:2})
      pen.nervous(pts,{a:.6,w:1.6})
      for(const [x,y] of pts.slice(1,3))pen.scribble(x,y,4,{w:1.4})
    }
    function bug(x,y,size,angle){
      g.save()
      g.translate(x,y);g.rotate(angle);g.scale(size,size)
      for(const s of [-1,1]){
        for(let i=-1;i<=1;i++)leg([[i*20,0],[i*36,40*s],[i*60-8,56*s],[i*78-16,82*s]])
        stroke([[35,s*6],[55,s*14],[76,s*34],[102,s*37]])
      }
      shell(-13,0,39,29,red);shell(28,0,19,22)
      stroke([[-51,0],[9,0]],2,chalk)
      for(const s of [-1,1])pen.knot(36,9*s,5)
      g.restore()
    }
    function hand(x,y,k){
      g.save();g.translate(x,y);g.rotate(-.27);g.scale(k,k)
      g.globalAlpha=.6
      const marks=ring(0,0,32,41)
      for(const [a,b] of [[-39,-47],[-17,-83],[1,-100],[20,-88],[36,-64]]){
        const p=[a*.55,-13]
        pen.line([p,[a,b]],{col:red,w:13})
        for(let i=0;i<60;i++){
          const u=rand(i+a)
          marks.push([p[0]+u*(a-p[0]),-13+u*(b+13)])
        }
      }
      g.fillStyle=red;g.beginPath();g.ellipse(0,0,32,42,0,0,tau);g.fill()
      for(const [a,b] of marks)pen.stipple(a,b,13,{n:12,a:.48})
      g.restore()
    }
    // A band of small ochre animals runs beyond the central picture.
    g.save()
    g.globalAlpha=.47
    for(const side of [-1,1]){
      for(let i=0;i<8;i++){
        const x=side*(325+i*142),y=100+52*sin(i*1.35+side+day)
        bug(x,y,.5+.18*sin(i),-.28+side*.3)
      }
      for(let j=0;j<13;j++){
        const x=side*(280+j*101)
        stroke(series(21,i=>[x+i*6*side,186+sin((x+i*6*side)/56)*16+rand(i+j)*5]),3,red)
      }
    }
    g.restore()
    hand(-354,-54,1.15);hand(531,-50,.8)
    for(let i=0;i<22;i++){
      const a=i*tau/22
      stroke([[306+47*cos(a),-98+47*sin(a)],[306+65*cos(a),-98+65*sin(a)]],3,red)
    }
    shape(ring(306,-98,37,37),red)
    for(let j=0;j<day;j++)stroke([[-245+j*9,151],[-241+j*9,128+rand(j)*7]],3,red)

    if(day===1){
      for(let i=0;i<13;i++){
        const x=i*33-195,y=sin(i*.55)*48
        for(const s of [-1,1])leg([[x,y],[x-8,y+39*s],[x-24,y+50*s],[x-46,y+76*s]])
        shell(x,y,24,32,i%3?red:'#dda864')
      }
      for(const s of [-1,1])stroke([[205,32],[215,32+s*33],[257,35+s*67]])
    }else if(day===3){
      for(const s of [-1,1]){
        stroke([[-218,0],[-132,0],[-78,106*s],[78,106*s],[122,0],[222,0]],3,s<0?red:black)
        for(let i=0;i<6;i++)stroke([[-46+i*18,-61],[-40+i*18,61]],9)
      }
      bug(-157,-18,.83,-.63)
      shell(193,0,18,18,red)
    }else if(day===4 || day===12){
      const path=series(69,i=>{
        const t=i/68
        return day===4?[-228+465*t,95*sin(t*6-.7)]:[48+(245-212*t)*cos(3+t*6.8),(160-116*t)*sin(3+t*6.8)]
      })
      pen.tube(path,path.map((_,i)=>39-i*.5),{fill:'#a74b29',w:3})
      path.forEach(([x,y],i)=>{
        if(i%3===0)shell(x,y,12-i*.14,10-i*.1)
        if(i%9===0)pen.scribble(x,y,4)
      })
      if(day===12)shape([[30,4],[66,-18],[99,-3],[118,-22],[115,15],[94,5],[64,17]],chalk)
      else for(let i=0;i<8;i++)pen.knot(126+i*14,-80-i*10,3)
    }else if(day===7){
      for(let i=0;i<30;i++){
        const a=i*tau/30
        leg([[180*cos(a),105*sin(a)],[201*cos(a),131*sin(a)],[222*cos(a+.05),141*sin(a+.05)],[244*cos(a+.09),158*sin(a+.09)]])
        shell(180*cos(a),105*sin(a),23,22,i===23?red:'#d2a266')
      }
      stroke(series(125,i=>[i*.54*cos(i*.16),i*.54*sin(i*.16)]),5,red)
    }else if(day===9){
      g.save();g.translate(-40,6);g.rotate(.52);g.scale(.92,.92)
      const ray=(i,r)=>[r*cos(i*tau/14),r*sin(i*tau/14)]
      for(let i=0;i<14;i++){
        pen.thread([0,0],ray(i,410),{sag:9,w:1.3})
        for(let j=1;j<=6;j++){
          const r=j*48+9*sin(i*2)
          pen.thread(ray(i,r),ray(i+1,j*48+9*sin((i+1)*2)),{sag:10,w:1.2})
        }
      }
      for(const s of [-1,1]){
        for(const pts of [
          [[12,5],[-45,104],[-146,128],[-215,76]],
          [[16,13],[6,108],[-62,166],[-139,165]],
          [[38,18],[75,96],[34,163],[-4,191]],
          [[47,9],[137,59],[181,19],[229,50]]
        ])leg(pts.map(([x,y])=>[x,s*y]))
      }
      shell(-54,0,81,69,'#d7a563');shell(37,0,46,43)
      for(const s of [-1,1]){
        shell(81,s*12,12,10,red)
        for(let i=0;i<3;i++)pen.knot(58-i*4,s*(6+i*9),5-i*.7)
      }
      g.restore()
    }else{
      for(const s of [-1,1]){
        const pts=series(85,i=>[i*5-210,s*78*cos(i*tau/84)])
        pen.tube(pts,9,{fill:s<0?red:chalk,w:2.6})
        for(let i=0;i<pts.length;i+=7)pen.knot(...pts[i],4)
      }
      bug(0,-78,.64,0)
    }
    // Broken seams, mineral flecks and rubbing over the paint.
    g.globalAlpha=.27
    for(let i=0;i<46;i++){
      let x=(rand(i+109)-.5)*w/unit,y=(rand(i+23)-.5)*h/unit
      if(Math.abs(x)<160)continue
      const pts=series(13,j=>[x+=rand(j*i+85)*23-9,y+=rand(i+j*8)*26-9])
      stroke(pts,rand(i)*2)
      stroke(pts.map(([a,b])=>[a+2,b]),1,chalk)
    }
    g.restore()
    g.fillStyle='#ffe2a850'
    for(let i=0;i<12000;i++)g.fillRect(rand(i)*w,rand(i+91)*h,rand(i+17)*4,1.5)
  }
  return {paint}
})()
