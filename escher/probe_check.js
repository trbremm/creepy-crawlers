// Test-only adapter. Compare two supplied recipes on the same measuring sheet.
({original,recovered})=>{
  const recipes={original,recovered};
  const models=Object.keys(recipes);
  const canvas=document.createElement('canvas');
  canvas.width=1200;
  canvas.height=780;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  function render(text){
    const steps=Garden.parse(text);
    Garden.render(canvas,Garden.compile(steps,steps.map(()=>24)));
    return ctx.getImageData(0,0,1200,780).data;
  }
  const baseline=render(original);
  const edits={
    unchanged:s=>s,
    count:s=>s.replace(/(?:five|5) leaves/,'7 leaves'),
    colour:s=>s.replace('green','red'),
    heldOut:s=>s.replace('green','blue')
  };
  function measure(model,input){
    const image=render(edits[input](recipes[model]));
    const regions=[0,0,0];
    for(let i=0;i<image.length;i+=4){
      if(image[i]===baseline[i] && image[i+1]===baseline[i+1] &&
         image[i+2]===baseline[i+2] && image[i+3]===baseline[i+3])continue;
      const x=i/4%1200;
      regions[x<420?0:x<780?1:2]++;
    }
    return regions;
  }
  const predictions={};
  for(const name of models){
    predictions[name]={};
    for(const input of ['unchanged','count','colour']){
      predictions[name][input]=measure(name,input);
    }
  }
  // The selector receives a yes/no question about the middle, no pixels or recipe text.
  const predict=(model,input)=>predictions[model][input][1]>0;
  const decide=(probes,answers=[],order=models)=>Hive.investigate({
    models:order,predict,probes,
    examples:[{input:'unchanged',observed:false},
      ...answers.map(observed=>({input:'colour',observed}))]
  });
  const control=decide(['count']);
  const question=decide(['count','colour']);
  const reversed=decide(['count','colour'],[],[...models].reverse());
  const conflict=decide([], [true,false]);
  const answers=[true,false].map(answer=>decide([], [answer]));
  // Only after selection, render a different colour for each possible author.
  const heldOut=models.map(model=>measure(model,'heldOut'));
  return {predictions,control,question,reversed,conflict,answers,heldOut};
}
