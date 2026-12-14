'use strict';
const {develop}=require('../genome_colonies.cjs');
const {sense}=require('./grow.cjs');
const {predict}=require('./read.cjs');

// One new pulse through the same tissue for every tape step.
function hatch({g,weights},cut={}) {
  const net=develop(g);
  if(cut.all) for(const node of net.nodes) node.inputs=[];
  return (state,symbol)=>predict(weights,sense(net,state,symbol,cut));
}
module.exports={hatch};
