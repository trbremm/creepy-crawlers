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

  const images=new Map()
  function plate(day){
    if(!images.has(day)){
      const image=new Image()
      image.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(cavePlates[day].svg)
      images.set(day,image.decode().then(()=>image))
    }
    return images.get(day)
  }

  function paint(canvas,day,image){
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
    for(let j=0;j<=day;j++)stroke([[-245+j*9,151],[-241+j*9,128+rand(j)*7]],3,red)

    // Transparent SVG ink shares the stone, cracks and moving lamplight.
    g.save()
    g.globalCompositeOperation='multiply'
    g.globalAlpha=.35
    g.drawImage(image,-264,-130,528,264)
    g.globalCompositeOperation='source-over'
    g.globalAlpha=.88
    g.drawImage(image,-264,-132,528,264)
    g.restore()
    canvas.dataset.scene=String(day)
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
  return {paint,plate}
})()
