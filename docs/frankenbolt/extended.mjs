import {habitat,random} from './habitat.mjs';
// Same sequence of noise draws, onsets and brakes. Only the time of relighting changes.
export function extended(board,seed,paired,delay=10){
  const rng=random(seed*7919), home=habitat(board,seed);
  for(let trial=0;trial<16;trial++){
    const onset=10+Math.floor(rng()*26), independent=5+Math.floor(rng()*48);
    let shadow;
    for(let t=0;t<62;t++){
      if(t===onset)shadow=home.position();
      home.tick({lamp:60,noise:rng()-.5,shadow,depth:t>=onset&&t<onset+delay+6 ? .65 : 0,
                 brake:t===(paired?onset+delay:independent)});
    }
  }
  return home;
}

