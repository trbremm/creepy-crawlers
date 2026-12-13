// Archived fixed-input probes. Independent of the moving pilot above.
(() => {
  const el = id => document.getElementById(id);
  function show() {
    const d = window.omissionReplay[Number(el('lane').value)-1];
    const r = d.rows.find(x=>x.arm===el('path').value && x.gap===+el('pauseTicks').value);
    const rows = r.scores.map(([novel,known,strong],i)=>{
      const tr = document.createElement('tr');
      for(const v of [['Quiet','Regular','Irregular'][i], novel, known, strong, (r.onset[i]/100).toFixed(2)]) {
        const td = document.createElement('td');
        td.textContent = v;
        tr.append(td);
      }
      return tr;
    });
    el('pairs').replaceChildren(...rows);
    el('residue').textContent = 'Largest field difference from quiet after irregular knocks: ' +
      r.delta[2].toPrecision(3) + '. ' + (d.places[0]===35 ? 'The reader recognised the copied strip.' :
      'The reader missed the copied strip.');
  }
  for(const key of ['lane','path','pauseTicks']) el(key).addEventListener('change',show);
  show();
})();
