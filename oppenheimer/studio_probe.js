([start, end, phase, stride]) => {
  const check = (v, why) => { if (!v) throw Error(why); };
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  function valid(parts, mount) {
    const spine = parts.filter(p => p[0] === 'plate');
    const joint = spine[mount-1];
    const distance = (a,b) => Math.hypot(a[1]-b[1],a[2]-b[2]);
    return same(parts.map(p=>p[0]), apprentice.rows.map(p=>p[0])) &&
      spine.slice(1).every((p,i)=>Math.abs(distance(p,spine[i])-43/3)<1e-8) &&
      parts.filter(p=>p[0]==='wing').every(p=>Math.abs(distance(p,joint)-9.24)<1e-8);
  }
  function arm(enabled) {
    const toy = studio(surface(1200,780).canvas,apprentice);
    Object.assign(toy.settings,{pair:true,depth:8,bend:3});
    toy.reset(490,0);
    const gaps=[], poses=[], prefix=[];
    let checked=0, fault=false;
    for(let i=-14;i<12;i++){
      const mount=i<0 ? start : end;
      // Preserve the mount pilot's multiplication order for exact pose replay.
      const offsetTime = stride === undefined || i <= 0 ? .16*Math.max(0,i+6) : .16*6+stride*i;
      Object.assign(toy.settings,{feedback:i<0 || enabled, mount, time:phase+offsetTime});
      const {subjects,gap,offset}=toy.draw();
      check(subjects.length===2,'pair');
      const frames=[];
      subjects.forEach(({left,right,top,bottom,skeleton,scale},j)=>{
        check(left>0 && right<1199 && left<right && top>10 && bottom<769,'clipping');
        check(scale===(j ? 2.85/(1+8/38) : 2.85),'scale');
        check(valid(skeleton,mount),'attachment');
        checked++;
        if(i===0 && j===0) {
          const damaged=structuredClone(skeleton);
          const plates=damaged.filter(p=>p[0]==='plate');
          const wing=damaged.find(p=>p[0]==='wing');
          for(const k of [1,2]) wing[k]+=plates[mount===6?4:mount][k]-plates[mount-1][k];
          fault=!valid(damaged,mount);
          check(fault,'missed neighbouring attachment');
        }
        frames.push([skeleton,scale,right-left,top,bottom]);
      });
      poses.push(frames);
      if(i<0) prefix.push([gap,offset]); else gaps.push(gap);
      if(i===0) prefix.push([gap,offset]);
    }
    return {poses,prefix,gaps,checked,fault};
  }
  const off=arm(false), on=arm(true);
  check(same(off.poses,on.poses) && same(off.prefix,on.prefix),'pose or start mismatch');
  return {on:on.gaps, off:off.gaps, poses:JSON.stringify(on.poses), prefix:on.prefix.slice(0,14),
          checked:on.checked, fault:on.fault && off.fault};
}
