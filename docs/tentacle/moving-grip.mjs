import {receivePressure} from './pressure-join.mjs';
import {gripWave} from './grip-wave.mjs';

// Spatial drum input. Each sampled patch belongs to one material section.
// The simulator supplies pressure and object association. The existing
// frozen drum cell and field kernel localise it on the moving arm.
export function samplePatch(arm, data, k, object, point, force) {
  if (object<0 || k<arm.S.length/2 || !(force>0)) return;
  const body=arm.bid[k];
  let along=0, lateral=0;
  for(let i=0;i<3;i++) {
    const delta=point[i]-data.xpos[3*body+i];
    along-=delta*data.xmat[9*body+3*i+2];
    lateral+=delta*data.xmat[9*body+3*i];
  }
  arm.patches.push({object,k,force,side:lateral>=0?1:-1,
    z:k*.1+Math.max(0,Math.min(.1,along))});
}

export function movingGrip(arm, feel, spacing, select=receivePressure) {
  const n=arm.S.length, first=n/2, object=arm.held;
  if(object<0) { arm.gripMap=null; return; }
  if(arm.gripMap?.object!==object) {
    arm.gripMap={object,site:arm.kc,old:-1,wave:gripWave(n-first),confirm:false,missed:0};
  }
  const map=arm.gripMap;
  const pressure=new Float64Array(n);
  const {nc,s}=feel.drumCells(spacing);
  const skin=new Float64Array(nc*8);
  for(const p of arm.patches) {
    if(p.object!==object) continue;
    pressure[p.k]+=p.force;
    const center=p.z*4/s-.5, sd=p.side>0?0:4;
    for(let j=Math.max(0,Math.floor(center)-4);j<=Math.min(4*nc-1,Math.ceil(center)+4);j++) {
      const h=Math.max(0,1-((j-center)/5)**2);
      skin[8*Math.floor(j/4)+sd+j%4]+=Math.log1p(p.force*h);
    }
  }
  map.pressure=pressure;
  // next is solely the current motor target. No old address is read back.
  map.next=-1;
  if (!pressure.some(x=>x>0)) {
    map.wave.listen(-1);
    map.confirm=false; map.missed++;
    return;
  }
  const {cells,seg,zc}=feel.drumField(skin,spacing,1);
  let peak=-1;
  for(let k=first;k<n;k++) if(pressure[k] && (peak<0 || Math.abs(seg[2*k])>Math.abs(seg[2*peak]))) peak=k;
  if(map.confirm) {
    if(pressure[map.site]>0 && map.wasOff && map.wasOn) {
      arm.transfers=(arm.transfers||0)+1;
      arm.lastTransfer={from:map.old,to:map.site};
    }
    map.confirm=false;
  }
  // The receiver shares a loaded tick before the donor is released.
  // After a gap or a jump we reacquire without counting a handoff.
  if(map.missed || Math.abs(peak-map.site)>1) {
    map.wave.listen(-1);
    map.site=peak; map.old=-1;
  } else {
    const receiver=select(pressure,map.site,peak);
    if(receiver!==map.site && receiver!==map.old) {
      const {power,loaded}=map.wave.listen(receiver-first,map.site-first);
      if(power>.5) {
        map.old=map.site; map.site=receiver; map.confirm=loaded;
      } else map.next=receiver;
    } else {
      map.wave.listen(-1);
      if(!pressure[map.site]) {map.site=peak; map.old=-1;}
    }
  }
  map.missed=0;
  arm.G={field:seg,cells,zc,on:0,seg:Math.min(n-2,peak),side:seg[2*peak]>0?1:-1};
}

export function shareGrip(arm,data) {
  const map=arm.gripMap;
  if(!map || arm.held!==map.object) return;
  const {site,next,old,pressure}=map;
  for(let k=arm.S.length/2;k<arm.S.length;k++) {
    // Keep the neighbouring cup ready. The previous cup stays off after transfer.
    const ready=k===site || k===next || (Math.abs(k-site)===1 && k!==old);
    const scale=k===next || (k===site && map.confirm) ? 1 : 1-arm.relief;
    arm.suck[k]=data.ctrl[arm.S[k]]=ready ? scale : 0;
  }
  map.wave.finish(pressure,arm.suck,arm.S.length/2);
  map.wasOff=old>=0 && arm.suck[old]===0;
  map.wasOn=arm.suck[site]>0;
}
