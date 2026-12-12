'use strict';
const {trial} = require('../docs/bolt/echo-roll.js');
const events = rows => rows.filter(r=>r.detected).map(r=>r.t);
function replay() {
  for (const kind of ['raw','aligned','predicted','delta','ear','earDelta']) {
    for (const floor of ['nominal','slick']) {
      let hits=0,extra=0,quiet=0,n=0,first;
      for(const rock of [-.93,0,.93]) for(const side of [-1,1])
        for(const world of [1109,3023,5699]) for(const strength of [.17,.3]) {
          const schedule = t=>t<25?0:t<55?205:t<89?-220:t<115?170:0;
          const opts = {world,side,rock,floor,kind,strength,schedule,length:150};
          const taps = [38,62,93,119];
          const control = events(trial({...opts,taps:[]}));
          const times = events(trial({...opts,taps}));
          const found = taps.filter(t=>times.some(k=>k>=t&&k<=t+2));
          hits+=found.length;
          n+=taps.length;
          extra+=times.length-found.length;
          quiet+=control.length;
          if (found.length!==4 || times.length!==4 || control.length)
            first ??= {world,side,rock,strength,times,control};
        }
      console.log(JSON.stringify({kind,floor,hits,n,extra,quiet,first}));
    }
  }
}
if (require.main===module) replay();
