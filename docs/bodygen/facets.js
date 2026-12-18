// Flat colour shapes made from projected joints. Coordinates stay in the toy frame.
(function (root) {
  'use strict';
  const dark = '#111839', low = '#233568', mid = '#365b96', blue = '#438dc1',
    light = '#60d4d0', glint = '#c9ffe3', orange = '#ff8754', red = '#b83b54';
  function polygon(g, colour, points) {
    g.beginPath();
    points.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y));
    g.closePath();
    g.fillStyle = colour;
    g.fill();
  }
  function mix(a, b, t) { return [a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t]; }

  // Bisect adjacent directions so both pieces end on the same pair of vertices.
  function sections(points, radii) {
    return points.map(([x,y], i) => {
      const a = points[Math.max(0,i-1)], b = points[Math.min(i+1,points.length-1)];
      const dx = b[0]-a[0], dy = b[1]-a[1], r = Array.isArray(radii) ? radii[i] : radii;
      const k = r / (Math.hypot(dx,dy) || 1);
      return [[x-dy*k,y+dx*k], [x+dy*k,y-dx*k]];
    });
  }

  function facets(P, shade, neck) {
    const g = P.ctx;
    const face = (colour, ...points) => polygon(g, colour, points);
    // The local outward side follows each bent joint pair.
    function sideAngle(a,b,c,d) {
      return Math.atan2(a[1]-b[1]+c[1]-d[1],a[0]-b[0]+c[0]-d[0]);
    }
    function tube(points, radii) {
      const edges = sections(points, radii);
      // Bridge the oblique first cross section to the head centre, under the skull.
      if (shade && neck) {
        const [a,b]=edges[0], n=Math.atan2(a[1]-b[1],a[0]-b[0]);
        face(shade(n),a,neck,points[0]);
        face(shade(n+Math.PI),points[0],neck,b);
      }
      // A solid underlay keeps the background out of antialiased triangle joins.
      polygon(g, dark, edges.map(e => e[0]).concat(edges.map(e => e[1]).reverse()));
      for (let i=1; i<edges.length; i++) {
        const [a,b] = edges[i-1], [c,d] = edges[i];
        const p = mix(a,b,0.42), q = mix(c,d,0.37);
        if (shade) {
          const n=sideAngle(a,b,c,d);
          face(shade(n,1),a,c,q,p);
          face(shade(n-.38),a,c,p);
          face(shade(n+Math.PI),p,q,d,b);
          face(shade(n+Math.PI+.38,1),b,p,d);
          face(shade(n+Math.PI,-1),b,mix(b,p,.24),d);
          face(shade(n,-1),a,mix(a,c,.88),mix(a,p,.28));
          continue;
        }
        face(i%2 ? blue : light, a,c,q,p);
        face(light, a,c,p);
        face(i%3 ? mid : low, p,q,d,b);
        face(low, b,p,d);
        face(dark, b,mix(b,p,0.24),d);
        face(glint, a, mix(a,c,0.88), mix(a,p,0.28));
      }
    }
    function leg(points, r) {
      const radii = Array.isArray(r) ? r : [r*1.5,r,r*0.36];
      const edges = sections(points, radii);
      for (let i=1; i<points.length; i++) {
        const [a,b] = edges[i-1], [c,d] = edges[i];
        if (shade) {
          const n=sideAngle(a,b,c,d);
          face(shade(n+Math.PI,1),a,b,d,c);
          face(shade(n),a,mix(a,b,.65),c);
          continue;
        }
        face(dark,a,b,d,c);
        face(i===1 ? blue : mid,a,mix(a,b,0.55),c);
      }
    }
    function ball(x,y,rx,{ry=rx,rot=0}={}) {
      g.save();
      g.translate(x,y);
      g.rotate(rot);
      g.scale(rx,ry);
      const a=[-1,-0.43], b=[-0.44,-1], c=[0.46,-0.88], d=[1,-0.24],
        e=[0.91,0.42], f=[0.38,0.92], h=[-0.57,1], j=[-1,0.49],
        p=[-0.53,-0.26], q=[0.36,0.1];
      face(dark,a,b,c,d,e,f,h,j);
      if (shade) {
        // Use the rotated ellipse gradient so a stretched plate catches light correctly.
        const rim=[a,b,c,d,e,f,h,j], centre=[-.12,.06];
        rim.forEach((v,i)=>{
          const w=rim[(i+1)%rim.length];
          const n=rot+Math.atan2((v[1]+w[1])/ry,(v[0]+w[0])/rx);
          face(shade(n),v,w,centre);
          face(shade(n+.25,-1),v,w,mix(v,centre,.38));
        });
        g.restore();
        return;
      }
      face(light,a,b,c,p);
      face(glint,a,b,mix(b,c,0.62),p);
      face(blue,p,c,d,q);
      face(mid,a,p,q,j);
      face(low,j,q,f,h);
      face(mid,q,d,e,f);
      face(blue,p,mix(b,c,0.62),c);
      face(light,c,d,q);
      face(dark,j,h,f,[-0.38,0.62]);
      face(orange,a,p,[-0.88,0.34]);
      g.restore();
    }
    function line(points,{w=1}={}) {
      const edges = sections(points,w*0.8);
      polygon(g,dark,edges.map(e=>e[0]).concat(edges.map(e=>e[1]).reverse()));
    }
    function curve(points,o={}) {
      if (!o.close) return line(points,o);
      const [a,b,c] = points;
      const notch = mix(a,mix(b,c,0.5),0.73);
      if (shade) {
        const n=Math.atan2(b[1]-c[1],b[0]-c[0]);
        face(shade(n,1,true),a,b,notch,c);
        face(shade(n,0,true),a,b,notch);
        face(shade(n+Math.PI,0,true),a,c,notch);
        return;
      }
      face(red,a,b,notch,c);
      face(orange,a,b,mix(b,notch,0.63));
      face(orange,a,c,mix(c,notch,0.42));
      face('#ffcc77',a,b,mix(b,notch,0.18));
    }
    function knot(x,y,r) {
      const diamond = (s,col) => face(col,[x-s,y],[x,y-s],[x+s,y],[x,y+s]);
      diamond(1.35*r,dark);
      diamond(0.72*r,'#ffcb71');
    }
    return { ...P, hipCover: 0.58, tube, leg, ball, curve, knot, line };
  }

  function backdrop(g, swimming) {
    g.fillStyle = swimming ? '#12355a' : '#f99468';
    g.fillRect(0,0,900,680);
    if (swimming) {
      polygon(g,'#1b5876',[[0,0],[900,0],[900,75],[670,99],[330,63],[0,135]]);
      for (const [x,w] of [[320,130],[482,33],[800,75]])
        polygon(g,'#26698866',[[x,0],[x+w,0],[x-230,530],[x-265,530]]);
    } else {
      const sun = Array.from({length:16},(_,i)=>[712+76*Math.cos(i*Math.PI/8),126+76*Math.sin(i*Math.PI/8)]);
      polygon(g,'#ffdf95',sun);
      polygon(g,'#c95360',[[0,214],[185,61],[293,151],[334,135],[466,229],[781,133],[900,177],[900,680],[0,680]]);
    }
    polygon(g,swimming?'#122948':'#793963',[[0,298],[128,451],[272,503],[575,479],[762,421],[900,289],[900,680],[0,680]]);
    polygon(g,dark,[[0,391],[74,464],[132,454],[214,556],[463,592],[710,522],[802,533],[900,420],[900,680],[0,680]]);
    polygon(g,'#090f28',[[0,531],[130,599],[294,617],[486,596],[775,614],[900,565],[900,680],[0,680]]);
  }

  // A close-up of the current pose. Only the display camera changes.
  function portrait(P,plan,pose,shade) {
    const g=P.ctx, fish=plan.locomotion==='undulate';
    g.save();
    backdrop(g,fish);
    let x=450,y=325,scale=112;
    if (fish) {
      const pts=root.BodyGen.spinePoints(plan,pose.bends);
      const head=plan.pieces[0], tail=plan.pieces.at(-1);
      const pad=tail.length*(0.36*tail.drag+0.32);
      const xs=pts.map(p=>p[0]), ys=pts.map(p=>p[1]);
      const left=Math.min(...xs)-pad, right=Math.max(head.length/2,Math.max(...xs)+pad);
      const top=Math.max(head.width,Math.max(...ys)+pad), bottom=Math.min(-head.width,Math.min(...ys)-pad);
      scale=Math.min(775/(right-left),465/(top-bottom));
      x-=scale*(left+right)/2;
      y+=scale*(top+bottom)/2;
    }
    const kit=facets(P,shade,fish ? [x,y] : null);
    root.BodyDraw.drawPlan(kit,plan,{...pose,x,y,th:0},{scale,eyes:true});
    if (!fish) {
      const nose = x + plan.nose[0] * scale;
      for (const side of [-1,1]) {
        kit.leg([[nose-10,y+side*20],[nose+33,y+side*35],[nose+61,y+side*69]],[5,4,1]);
        kit.knot(nose-16,y+side*15,7);
      }
    }
    g.textAlign='center';
    g.font='bold 22px monospace';
    g.fillStyle=glint;
    g.fillText(fish ? 'FISH   /   '+plan.joints.length+' JOINTS' :
      'PILLBUG   /   '+plan.limbs.length+' LEGS   /   PLAN PREVIEW',450,647);
    g.restore();
  }
  function style(P,name) {
    if (name==='facets') return facets(P);
    return name==='pen' ? root.DaVinci.pen(P) : P;
  }
  // Older views have no kit. Adapt full discs only, keeping partial arcs
  // (angles and gauges), labels, fills and pointer transforms native.
  // Never touch prototypes, offscreen canvases or the solver.
  function discs(ctx, view) {
    const arc = ctx.arc, ellipse = ctx.ellipse;
    const turn = Math.PI * 2;
    function ring(x,y,rx,ry,rot,start,end,ccw) {
      const n = view.mode === 'facets' ? 8 : 32;
      const c = Math.cos(rot), s = Math.sin(rot);
      for (let i=0; i<=n; i++) {
        const a = start + (ccw ? -1 : 1) * turn * i/n;
        const k = n === 8 ? 1 : 1 + 0.037 * Math.sin(7*a) + 0.025 * Math.sin(11*a);
        const dx = rx*k*Math.cos(a), dy = ry*k*Math.sin(a);
        ctx.lineTo(x + c*dx - s*dy, y + s*dx + c*dy);
      }
      view.draws++;
    }
    ctx.arc = function (x,y,r,a,b,ccw) {
      if (r >= 2 && (ccw ? a-b : b-a) >= turn) return ring(x,y,r,r,0,a,b,ccw);
      return arc.apply(this, arguments);
    };
    ctx.ellipse = function (x,y,rx,ry,rot,a,b,ccw) {
      if (Math.min(rx,ry) >= 2 && (ccw ? a-b : b-a) >= turn) return ring(x,y,rx,ry,rot,a,b,ccw);
      return ellipse.apply(this, arguments);
    };
    return () => { ctx.arc = arc; ctx.ellipse = ellipse; };
  }

  Object.assign(root.DaVinci,{ facets, portrait, style, discs });
})(globalThis);
