// All inputs are published measurements or invented examples. No saved state.
(() => {
  'use strict';
  const id = s => document.getElementById(s);
  const {kind,data} = JSON.parse(id('trial-data').textContent);
  const ctx = id('trial').getContext('2d'), pen = Pyro.kit(ctx);
  const form = id('settings'), fields = [];
  function choose(label, options, start=0) {
    const field = document.createElement('label');
    field.textContent = label;
    const select = document.createElement('select');
    options.forEach((v,i)=>select.add(new Option(v,i,i===start,i===start)));
    field.append(select);
    form.append(field);
    fields.push(select);
  }
  function explain(text, mode='Illustrative model') {
    id('instruction').textContent = text;
    id('mode').textContent = mode;
  }
  function bars(title, rows, message, maximum) {
    pen.label(title,40,65,{size:35,bold:true});
    const step = 365/rows.length;
    rows.forEach(([label,n],i)=>{
      const y = 110 + step*(i+.45);
      pen.label(label,40,y+10,{size:28});
      pen.line([[296,y],[806,y]],{a:.27,w:3,seed:i});
      const end = 296+510*n/maximum;
      if (n) pen.line([[296,y],[end,y]],{w:12,a:.64,seed:i});
      pen.ball(end,y,17,{wash:Pyro.tint(i%2?'ember':'ochre',.7)});
      pen.label(String(n),866,y+10,{size:29,align:'right',bold:true});
    });
    id('reading').textContent = message;
  }
  const recorded='Recompute from recorded observations';
  let run;
  switch (kind) {
    case 'forecast':
      explain('A single pulse gives the starting number. Each fold doubles its distance from the nearer end of the interval. Can the last layer tell which half it lands in? Block the middle crossing for one tick and compare. Half right is 128.', 'Frozen curved network · seed 71');
      choose('Block the crossing',['Never','Tick 2','Tick 3']);
      choose('Read the last layer',['Tick 3','Tick 6']);
      run=(cut,delay)=>{
        const {level,idx,w,drive,gain,bias,x,noise,heads}=data;
        const [center,weights]=heads[delay], tick=delay?6:3;
        const totals=[0,0,0,0];
        let now=new Float64Array(level.length), next=now.slice();
        for(let trial=0;trial<x.length;trial++){
          now.fill(0);
          for(let t=0;t<=tick;t++){
            const eta=noise[t][Math.floor(trial/16)];
            for(let i=0;i<level.length;i++){
              let sum=0;
              const closed=cut && t===cut+1 && level[i]===2;
              for(let j=0;j<idx[i].length;j++){
                const source=idx[i][j];
                if(!closed || level[source]!==1) sum+=w[i][j]*now[source];
              }
              next[i]=Math.tanh(gain*sum+bias[i]+eta[i]+(t?0:1.2*(x[trial]-.5)*drive[i]));
            }
            [now,next]=[next,now];
          }
          const scores=[0,0,0,0];
          for(let i=0,j=0;i<level.length;i++) if(level[i]===3){
            for(let k=0;k<4;k++) scores[k]+=(now[i]-center[j])*weights[j][k];
            j++;
          }
          let truth=x[trial];
          for(let k=0;k<4;k++){
            if((scores[k]>0)===(truth>.5)) totals[k]++;
            truth=1-Math.abs(2*truth-1);
          }
        }
        const names=['Start','One fold','Two folds','Three folds'];
        bars('Correct out of 256 at tick '+tick,names.map((n,i)=>[n,totals[i]]),
          names.map((n,i)=>n+' '+totals[i]).join(' · ')+'. Each bar uses the same 256 starting values.',256);
      };
      break;
    case 'waves':
      explain('Hold the tick fixed and change the mesh. How many different waves can one positive address identify?', recorded);
      choose('Mesh',['Lexical','Ordinary']);
      choose('Tick',[5,4]);
      choose('Seed',Object.keys(data));
      run=(mesh,tick,seed)=>{
        const r=Object.values(data)[seed].find(v=>v.name===['lexical','ordinary'][mesh] && v.tick===5-tick);
        bars('Tick '+r.tick+' · '+r.name,[['Different waves',r.distinct],['Usable addresses',r.uniqueSingle],['Silent',r.silent],['Ambiguous',r.ambiguous]],
          r.uniqueSingle+' unique single addresses from 24 inputs. A distinct wave can still activate several sites.',24);
      };
      break;
    case 'trail':
      explain('Keep the same starts. Count both ground covered and stalls. Compare one seed with the pooled result.',recorded);
      choose('Starts',['All',...new Set(data.map(r=>r.seed))]);
      choose('Floor',['Both','Level','Uneven']);
      choose('Measure',['Cells visited','Stalls']);
      run=(seed,floor,measure)=>{
        const rows=data.filter(r=>(!seed || r.seed===Number(fields[0].selectedOptions[0].text)) && (!floor || Number(r.terrain)===floor-1));
        const values=['aurora','lumen','lumen_release'].map(a=>rows.reduce((n,r)=>n+r.arms[a][measure],0));
        bars(measure?'Stalls':'Cells visited',['Aurora','Lumen','Fast release'].map((s,i)=>[s,values[i]]),
          rows.length+' starts. Aurora minus fast release = '+(values[0]-values[2])+'. '+(measure?'Fewer stalls are better.':'Counted separately in each run.'),Math.max(1,...values));
      };
      break;
    case 'recall':
    case 'repair': {
      const tasks=Object.keys(data);
      explain('Remove or change inputs. Find the fewest edits to undo by testing all subsets against the recorded answers.',recorded);
      choose('Operation',tasks);
      for (let i=0;i<5;i++) choose('Change '+(i+1),['Keep','Change'],i<(kind==='recall'?4:2)?1:0);
      run=(task,...bits)=>{
        const name=tasks[task], table=data[name];
        const labels=name==='analogy' ? bits.map((_,i)=>'Withdraw example '+(i+1)) :
          ['menu','phrase'].includes(name)?['Change case','Pad spaces','Add question mark','Reverse order','Replace member']:
          ['Replace word one','Replace word two','Replace word three','Change case','Pad spaces'];
        fields.slice(1).forEach((el,i)=>el.parentNode.firstChild.textContent=labels[i]);
        const mask=bits.reduce((m,b,i)=>m+(b<<i),0);
        const size=n=>n.toString(2).split('1').length-1;
        const fixes=table.map((v,i)=>i).filter(i=>(mask&i)===i && table[mask^i]).sort((a,b)=>size(a)-size(b));
        const best=fixes[0];
        const advice=best===undefined?'No subset restores it.':best===0?'The destination still works. Leave it alone.':
          'Undo '+labels.filter((_,i)=>best&(1<<i)).join(' and ')+'.';
        bars(name+' · input '+mask,[['Changed inputs',size(mask)],['Smallest undo',best===undefined?0:size(best)]],advice+' '+fixes.length+' working subsets.',5);
      };
      break;
    }
    case 'return':
      explain('Compare the next prediction after a genuine or misleading return. All five streams are synthetic.',recorded);
      choose('Pattern',['Genuine return','False return']);
      run=flip=>{
        const scores=flip?data.falseReturn:data.return;
        bars('Correct after the return',[['Adaptive',scores.adaptive],['Erase address',scores.erase],['Rotate address',scores.rotate],['No rhythm',scores.noRhythm]],
          'Five invented cases per arm. These hints have no authority over a real choice.',5);
      };
      break;
    case 'rest':
      explain('Start with an awake or resting memory. Set fatigue between the two learned thresholds and compare. This models the fitted boundaries only.');
      choose('Starting state',['Awake','Resting']);
      choose('Fatigue',Array.from({length:21},(_,i)=>(i*5)+'%'),10);
      run=(old,i)=>{
        const f=i/20, rest=old?f>data.off:f>=data.on;
        bars('Rest memory · '+(rest?'resting':'awake'),[['Wake below',Math.round(data.off*100)],['Fatigue',i*5],['Sleep at',Math.round(data.on*100)]],
          'The next state is '+(rest?'resting.':'awake.')+' The thresholds come from the saved school. This does not simulate the motor circuit.',100);
      };
      break;
    case 'verb':
      explain('Change the verb between two balls. This tiny vocabulary illustrates the recorded reader failure without running its trained pupils.');
      choose('Sentence',['Two balls tell each other','Two balls share a signal']);
      run=word=>{
        for (const x of [180,720]) pen.ball(x,245,88,{wash:Pyro.tint('ochre',.48)});
        if (!word) pen.arrow(290,245,610,245);
        pen.label(word?'share':'tell',450,142,{size:44,align:'center'});
        id('reading').textContent=word?'Two objects. No recognised action.':'Two objects and a call between them.';
      };
      break;
    case 'swap':
      explain('Exchange every pair of neighbours among eight cells. A single marked neighbour breaks the swaps that move it. A blank patch cannot expose that difference.');
      choose('Visible evidence',['One exception hidden','Exception revealed','Only a blank patch']);
      choose('Exceptional position',[1,2,3,4,5,6,7,8]);
      run=(mode,pos)=>{
        let allowed=0;
        for(let a=0;a<8;a++) for(let b=a+1;b<8;b++){
          if(mode===1 && (pos===a || pos===b))continue;
          allowed++;
          pen.line([[112+a*92,155],[112+b*92,355]],{a:.55,w:2,seed:allowed});
        }
        for(let a=0;a<8;a++)for(const y of [155,355])pen.ball(112+a*92,y,a===pos?18:11);
        pen.label(allowed+' permitted swaps',60,76,{size:35});
        id('reading').textContent=(28-allowed)+' of 28 swaps ruled out. The exceptional patch is supplied by hand.';
      };
      break;
    case 'order':
      explain('Remember the middle item. Rearrange the menu and compare remembering an identity with remembering a position.');
      choose('New menu',['A · C · B','A · B · C','A · C · D']);
      choose('Evidence',['B twice','One each for A and B']);
      run=(i,tie)=>{
        const items=['ACB','ABC','ACD'][i], ok=!tie && items.includes('B');
        bars('Menu · '+items,[['Initial position',2],['B now',items.indexOf('B')+1]],
          'Position two gives '+items[1]+'. '+(ok?'Identity still gives B.':'Changed set or tied votes. Stay quiet.'),3);
      };
      break;
    case 'recent':
      explain('An invented stream switches from A to B. Count predictions made before each new answer. Compare the last value with a five-choice majority.');
      choose('New B choices',[1,2,3,4,5,6,7,8],2);
      choose('Observe answers',['Yes','No']);
      run=(i,cut)=>{
        const past=cut?[]:Array(5).fill('A');
        let last=0,majority=0;
        for(let j=0;j<=i;j++) {
          last+=Number(past.at(-1)==='B');
          majority+=Number(past.slice(-5).filter(x=>x==='B').length>=3);
          if(!cut)past.push('B');
        }
        bars('Correct after the switch',[['Last choice',last],['Majority',majority]],cut?'No observations. Both stay quiet.':(i+1)+' invented B choices after five A choices. No profile is stored.',i+1);
      };
      break;
    case 'school':
      explain('Change one observation in a two-room example. The school treats fewer than eight cells or more than twelve stalls as a failure. The hive tests which conditions could explain it.','Live question selection · example observations');
      choose('Cells visited',[7,8,9]);
      choose('Stalls',[0,12,13]);
      run=(cells,stalls)=>{
        const fail=cells+7<8 || [0,12,13][stalls]>12;
        const examples=[{input:0,observed:false},{input:7,observed:fail}];
        const vote=Hive.investigate({models:[0,1,2,3,4,5,6,7,8],examples,probes:[6,5,3,1,2,4],
          predict:(cause,mask)=>cause!==8 && (cause&mask)===cause});
        bars('Possible explanations',[['Before',9],['After',vote.candidates.length]],
          vote.ask===null?'No disagreement remains. The schedule can supply a control.':'The next separating room has mask '+vote.ask+'. No new body is trained here.',9);
      };
      break;
    case 'pose':
    case 'bytes': {
      const pose=kind==='pose';
      explain(pose?'Two invented paths have the same endpoints. Move only the middle pose and compare the endpoint check with a full replay.':'Restore an invented byte sequence from its run lengths. Change one byte and test whether the same length guarantees an exact copy. No files are touched.');
      choose(pose?'Middle pose':'Restored byte',['Changed','Unchanged']);
      run=same=>{
        const before=pose?[1,2,3]:[1,1,1,2,2];
        const after=pose?[1,2,3]:[[1,3],[2,2]].flatMap(([x,n])=>Array(n).fill(x));
        if(!same)after[Math.floor(after.length/2)]++;
        for(const [j,row] of [before,after].entries()){
          const points=row.map((v,i)=>[150+i*600/(row.length-1),210+j*213-v*45]);
          pen.line(points,{w:4});points.forEach(p=>pen.ball(...p,14));
          pen.label(j?'Replay':'Original',35,110+j*213,{size:26});
        }
        id('reading').textContent=(pose?'Endpoint':'Length')+' matches. '+(before.every((x,i)=>x===after[i])?'Every value matches.':'The full comparison failed.');
      };
      break;
    }
    case 'events': {
      explain('Try one pulse, then twelve. Switch from echoing the cue to reporting one or many. Swap the contact to see what the sheet loses.', 'Live sheet · trained binary output');
      choose('Pulses',Array.from({length:12},(_,i)=>i+1),11);
      choose('Question',['Echo the cue','One or many?']);
      choose('Cue',['Zero','One'],1);
      choose('Contact',['Trained','Disconnected','Swapped']);
      choose('School',['Copper echoes','Gold echoes']);
      run=(n,task,cue,contact,school)=>{
        const board=structuredClone(data[school]);
        if(contact===1)delete board.inhibition;
        if(contact===2)board.inhibition=board.inhibition.map(i=>5-i);
        const b=window.makeEventSheet(board,'selected');
        const filler=2+(school^task),count=n+1;
        const tokens=[cue,...Array(count).fill(filler),5-filler];
        const names=['0','1','C','G'];
        const heard=[];
        pen.label('Arrivals',40,56,{size:31,bold:true});
        pen.label('Admitted',99,204,{size:31,bold:true});
        let passed=0;
        tokens.forEach((s,i)=>{
          const x=58+i*60,ok=b.arrival(s);
          if(ok){heard.push(s);if(i>0&&i<=count)passed++;}
          if(ok)pen.line([[x,130],[x,229]],{a:.45,w:2,seed:i});
          for(const y of ok?[105,256]:[105]){
            pen.ball(x,y,24,{wash:Pyro.tint(s===2?'ember':'ochre',s < 2 ? .13 : .49)});
            pen.label(names[s],x,y+9,{size:24,align:'center',bold:true});
          }
          if(!ok)pen.circle(x,256,7,{a:.42});
        });
        const answer=b.motor(),expected=task?Number(n>0):cue;
        const label=x=>x===null?'quiet':task?['one','many'][x]:String(x);
        pen.label('Last three',40,353,{size:29,bold:true});
        heard.slice(-3).forEach((s,i)=>{
          const x=85+105*i;
          pen.ball(x,421,36,{wash:Pyro.tint(s===2?'ember':'ochre',.38)});
          pen.label(names[s],x,432,{size:32,align:'center',bold:true});
        });
        pen.line([[365,421],[505,421]],{w:4});
        pen.label('Sheet says',553,353,{size:29,bold:true});
        pen.label(label(answer),557,447,{size:64,bold:true});
        id('reading').textContent=passed+' of '+count+' pulses admitted. Expected '+label(expected)+'. '+(answer===expected?'Match.':'Miss.')+' C is copper and G is gold. The other colour ends the run.';
      };
      break;
    }
    case 'match':
      explain('Reconstruct a recorded comparison. Pick the outcome that belongs with the observation. This puzzle checks the record only.','Evidence puzzle');
      choose('Observation',data.map(r=>r[0]));
      choose('Outcome',[...data.map(r=>r[1]),'No recorded outcome'],data.length);
      run=(i,j)=>{
        const ok=j<data.length && data[i][1]===data[j][1];
        bars('Match the evidence',[['Observation',i+1],['Outcome',j+1]],ok?'Matches · '+data[i][2]:'That pairing is not in this record.',data.length+1);
      };
      break;
  }
  function draw() {
    ctx.reset();
    pen.ground(900,510,21);
    run(...fields.map(el=>el.selectedIndex));
  }
  form.addEventListener('change',draw);
  id('restore').onclick=()=>{form.reset();draw();};
  draw();
  document.fonts.ready.then(draw);
})();
