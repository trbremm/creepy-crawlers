// A bounded developmental extension of the seed 11 colony. No learned state at birth.
const colony=require('./kraken_colony.cjs');
const genome={version:1,colony:colony.founder,plasticity:{depth:3,rate:.08,expression:.25}};
function read(g){
  const valid=(x,fields)=>x&&Object.getPrototypeOf(x)===Object.prototype&&Object.keys(x).sort().join(',')===fields;
  if(!valid(g,'colony,plasticity,version')||g.version!==1||!valid(g.plasticity,'depth,expression,rate'))
    throw Error('Invalid forecast genome');
  const {depth,rate,expression}=g.plasticity;
  if(!Number.isInteger(depth)||depth<1||depth>3||!Number.isFinite(rate)||rate<=0||rate>.25||
     !Number.isFinite(expression)||expression<=0||expression>.5)throw Error('Invalid plasticity');
  return {nodes:colony.read(g.colony).nodes,plasticity:{depth,rate,expression}};
}
module.exports={read,genome};
