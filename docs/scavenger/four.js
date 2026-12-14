// Match the frozen pick tree on the four-column witness in scavenger/audit.py.
(() => {
  let cut = false, swap = false;
  function show() {
    const order = swap ? [0,2,1,3] : [0,1,2,3];
    const cols = ['0000','0011','1000','0010'].map(s=>order.map(i=>Number(s[i])));
    const names = 'ABCD';
    el('matrix').textContent = ['     00  01  10  11',...order.map((j,i)=>
      names[i]+'    '+cols.map(c=>c[i]).join('   '))].join('\n');
    const ask = ([a,b,c,d]) => {
      const u = a^b, v = c^d, w = cut ? 0 : a^c;
      return u ? v : v ? 0 : w;
    };
    const first = Math.max(0,cols.findIndex(ask));
    let wins = 0;
    const steps = [];
    for (let bit of [0,1]) {
      const live = [0,1,2,3].filter(i=>cols[first][i]===bit);
      if (!live.length) continue;
      const second = cols.findIndex((c,i)=>i!==first && live.length===2 && c[live[0]]!==c[live[1]]);
      steps.push('Reply '+bit+' leaves '+live.map(i=>names[i]).join('')+
        (second<0 ? '. One more answer cannot separate them.' : '. Ask '+rows[second]+'.'));
      if (second>=0) wins += live.length;
    }
    el('decision').textContent = 'First ask '+rows[first]+'. '+steps.join(' ')+' Found '+wins+' of 4.';
    el('cut').textContent = cut ? 'Restore A–C' : 'Cut A–C';
    el('order').textContent = swap ? 'Undo swap' : 'Swap B and C';
  }
  el('cut').onclick = () => {cut=!cut;show()};
  el('order').onclick = () => {swap=!swap;show()};
  show();
})();
