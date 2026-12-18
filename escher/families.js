// Input is a print, never the editor. Search shared bodies and local count edits.
// Each block uses its first visible count as default. Other defaults remain unknown.
const Families=(()=>{
  const names=['alba','brio','cora','doro'];
  const ord=['first','second','third','fourth'];

  function parts(text){
    const defs=new Map();
    for(const line of text.split('\n')){
      const m=line.match(/^A (\w+) is (.+)\.$/);
      if(m)defs.set(m[1],m[2]);
    }
    const draw=text.split('\n').pop().match(/^Draw (.+)\.$/);
    if(!draw)throw Error('Missing print description.');
    return draw[1].split(' beside ').map(use=>{
      const name=use.split(' ').pop(), top=defs.get(name);
      const join=top.match(/^a (\w+) with a (\w+) at its tip$/);
      const body=join?defs.get(join[1]):top, cap=join?defs.get(join[2]):'';
      const count=body.match(/with (\d+) (leaves|suckers|petals)\b/);
      const key=body.replace(/with \d+ (leaves|suckers|petals)\b/,'with * $1')+'|'+cap;
      return {key,body,cap,count:count?.[1],mark:count?.[2],mirror:use.includes('mirrored')};
    });
  }

  function recipe(items,links){
    const defs=[],uses=[],edits=[];
    links.forEach((root,i)=>{
      const name=names[root], item=items[i];
      if(i===root){
        defs.push('A '+name+' is '+item.body+'.');
        if(item.cap){
          defs.push('A '+name+'cap is '+item.cap+'.');
          defs.push('A '+name+'bud is a '+name+' with a '+name+'cap at its tip.');
        }
      }else if(item.count!==items[root].count){
        const index=links.slice(0,i).filter(r=>r===root).length;
        edits.push('Give the '+ord[index]+' '+name+' '+item.count+' '+item.mark+'.');
      }
      uses.push('a '+(item.mirror?'mirrored ':'')+name+(item.cap?'bud':''));
    });
    return [...defs,'Draw '+uses.join(' beside ')+'.',...edits].join('\n');
  }

  async function read(image){
    const inverse=await describeInk(image), items=parts(inverse.text);
    const canvas=document.createElement('canvas');
    canvas.width=image.width;canvas.height=image.height;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    const models=[],probes=[];
    for(let i=0;i<items.length;i++)for(let j=i+1;j<items.length;j++){
      if(items[i].key===items[j].key)probes.push([i,j]);
    }
    function visit(links){
      const i=links.length;
      if(i<items.length){
        for(const root of [...new Set(links),i]){
          if(items[root].key===items[i].key)visit([...links,root]);
        }
        return;
      }
      const text=recipe(items,links), steps=Garden.parse(text);
      Garden.render(canvas,Garden.compile(steps,steps.map(()=>24)));
      const pixels=ctx.getImageData(0,0,image.width,image.height).data;
      if(pixels.every((x,k)=>x===image.data[k]))models.push({links,text});
    }
    visit([]);
    return {inverse,models,probes};
  }

  function ask(search,examples=[]){
    const {models,probes}=search;
    const answer=Hive.investigate({models,examples,probes,
      predict:(m,[i,j])=>m.links[i]===m.links[j]});
    if(answer.ask){
      const [i,j]=answer.ask;
      answer.prompt='Counting from the left, if you recolour the body definition for drawing '+
        (i+1)+', should drawing '+(j+1)+' change too?';
    }
    return answer;
  }
  return {read,ask};
})();
