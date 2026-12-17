// Isolated mutable spare. No operations on the original parental record.
export function hatch([left,right,seam],mirror) {
  if (![left,right].every(x=>Number.isInteger(x)&&x>=0&&x<8) ||
      ![1,2].includes(seam) || typeof mirror!=='boolean') throw Error('bad fork');
  const bits=[0,1,2].map(j=>((j<seam?left:right)>>j)&1);
  function flip(j) {
    if (![0,1,2].includes(j)) throw Error('bad switch');
    bits[j]^=1;
  }
  function develop() {
    const [b,c,a]=bits;
    const ends=b ? [a&c,a&c] : [a,c];
    if (mirror) ends.reverse();
    return ends[0]+2*b+4*ends[1];
  }
  return {flip,develop,recipe:()=>bits.join('')};
}
