// Drawing DNA v2. Coordinates in drawing units, angles in radians.
// Sockets live in rigid local frames. Visual stretch never stretches a joint.
const DrawingRig=(()=>{
  function check(ok) { if(!ok) throw Error('Invalid drawing DNA v2'); }
  const point=(p,n)=>Array.isArray(p)&&p.length===n&&p.every(v=>Number.isFinite(v)&&Math.abs(v)<=1000);
  const id=s=>typeof s==='string' && /^[a-z][a-z0-9_]{0,40}$/.test(s);
  function rotate([u,v],a) {
    return [u*Math.cos(a)-v*Math.sin(a),u*Math.sin(a)+v*Math.cos(a)];
  }
  function at([x,y,a],offset) {
    const [u,v]=rotate(offset,a);
    return [x+u,y+v];
  }
  const gap=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);

  function grow(input,library) {
    const dna=structuredClone(input);
    const {parts,joints,root,drive}=dna;
    check(dna.format==='drawing-rig-v2' && Array.isArray(parts) && parts.length>0 &&
      parts.length<=64 && Array.isArray(joints) && joints.length===parts.length-1 && point(drive,3));
    const nodes=new Map(), incoming=new Map(), layers=new Set(), links=new Set();
    for(const p of parts) {
      check(id(p.id) && id(p.role) && !nodes.has(p.id) && point(p.rest,3) &&
        point(p.scale,2) && p.scale.every(x=>x>0 && x<=10) &&
        Number.isSafeInteger(p.layer) && !layers.has(p.layer) &&
        id(p.form) && Object.hasOwn(library,p.form) && ['solid','thin'].includes(p.material) &&
        p.sockets && typeof p.sockets==='object' && !Array.isArray(p.sockets));
      for(const [k,v] of Object.entries(p.sockets)) check(id(k)&&point(v,2));
      nodes.set(p.id,p);
      layers.add(p.layer);
    }
    check(nodes.has(root));
    for(const j of joints) {
      check(id(j.id)&&!links.has(j.id)&&Array.isArray(j.between)&&j.between.length===2 &&
        Array.isArray(j.ports)&&j.ports.length===2&&j.ports.every(id));
      links.add(j.id);
      const [a,b]=j.between;
      check(nodes.has(a)&&nodes.has(b)&&a!==b&&b!==root&&!incoming.has(b));
      const parent=nodes.get(a),child=nodes.get(b);
      const [u,v]=j.ports;
      check(Object.hasOwn(parent.sockets,u)&&Object.hasOwn(child.sockets,v));
      const from=parent.sockets[u],to=child.sockets[v];
      check(gap(at(parent.rest,from),at(child.rest,to))<1e-8);
      check(j.kind==='lock' || (j.kind==='hinge' && point(j.wave,3) && Math.abs(j.wave[0])<=1));
      incoming.set(b,{parent,from,to,j});
    }
    const ordered=[],seen=new Set(),active=new Set();
    function visit(p) {
      if(seen.has(p)) return;
      check(!active.has(p));
      active.add(p);
      if(p.id!==root) {
        check(incoming.has(p.id));
        visit(incoming.get(p.id).parent);
      }
      active.delete(p);seen.add(p);ordered.push(p);
    }
    parts.forEach(visit);
    const paint=[...parts].sort((a,b)=>a.layer-b.layer);
    function pose({time=0,bend=0,travel=0,release=null,still=false}={}) {
      check(point([time%100,bend,travel],3));
      const frames=new Map(),anchors=[];
      const [x,y,a]=nodes.get(root).rest, [dx,dy,w]=drive;
      if(release!==null) {
        const joint=incoming.get(release);
        check(joint && joint.parent.id===root && joint.j.kind==='lock');
      }
      for(const p of ordered) {
        if(p.id===root) {
          frames.set(root,[x+dx*travel,y+dy*travel,a+w*travel]);
          continue;
        }
        const {parent,from,to,j}=incoming.get(p.id);
        const base=frames.get(parent.id),anchor=at(base,from);
        let turn=0;
        if(!still && j.kind==='hinge') {
          const [amp,speed,phase]=j.wave;
          turn=amp*Math.sin(time*speed+phase)+bend*.025;
        }
        const angle=base[2]+p.rest[2]-parent.rest[2]+turn;
        const [u,v]=rotate(to,angle);
        let frame=[anchor[0]-u,anchor[1]-v,angle];
        if(p.id===release) {
          // A lock released at travel zero retains its initial tangential velocity.
          const [X,Y,A]=p.rest;
          frame=[X+travel*(dx-w*(Y-y)),Y+travel*(dy+w*(X-x)),A];
        }
        frames.set(p.id,frame);
        anchors.push({id:j.id,parent:parent.id,child:p.id,anchor,tip:at(frame,to),
          kind:p.id===release?'free':j.kind});
      }
      return {frames:Object.fromEntries(frames),anchors};
    }
    const rest=pose({still:true});
    for(const p of parts) check(gap(rest.frames[p.id],p.rest)<1e-8 &&
      Math.abs(rest.frames[p.id][2]-p.rest[2])<1e-8);
    function project(options,side) {
      const {frames,anchors}=pose(options);
      const skeleton=paint.map(p=>{
        const [x,y,a]=frames[p.id];
        return [library[p.form],side*x,y,p.scale[0],side*p.scale[1],
          side===1?a:Math.PI-a,p.material,p.id];
      });
      return {skeleton,frames,anchors,root,side};
    }
    return {pose,project,save:()=>structuredClone(dna)};
  }
  return {grow};
})();
